"""Render wrapper for demo videos (dev only, never submitted): runs a task file unchanged, adds a front-3/4 camera to
the scene, and saves every control step's frames from four cameras (top, front-3/4, left wrist, right wrist) at
full resolution into $RENDER_DIR. make_grid.py then builds the labelled 2x2 video. Works with any task file and
helper kit (it installs its own hooks).

    RENDER_TASK=/path/to/task.py RENDER_DIR=/tmp/frames inspect-robots run ... -E task=render_views.py \
        -E cam_width=640 -E cam_height=360 ...
    # closed-loop (cabledemo) demos, run from the task folder:
    RENDER_TASK=/path/to/task.py RENDER_DIR=/tmp/frames python cabledemo.py render_views.py OUT --no-record \
        --cam-width 640 --cam-height 360

Optional: FRONT_EYE="x,y,z" and FRONT_AT="x,y,z" (world, metres above the floor) move the front-3/4 camera.
"""

import importlib.abc
import importlib.util
import os
import pathlib
import sys

import numpy as np

_task_path = pathlib.Path(os.environ["RENDER_TASK"]).resolve()
sys.path.insert(0, str(_task_path.parent))
_spec = importlib.util.spec_from_file_location("render_task", _task_path)
_T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_T)

OBJECTS, SCENE, score, success = _T.OBJECTS, _T.SCENE, _T.score, _T.success
if hasattr(_T, "demo"):
    demo = _T.demo
if hasattr(_T, "demo_script"):      # closed-loop demos: python cabledemo.py render_views.py OUT ...
    demo_script = _T.demo_script

OUT = pathlib.Path(os.environ.get("RENDER_DIR", "/tmp/render_frames"))
OUT.mkdir(parents=True, exist_ok=True)
TOP = 0.7475
EYE = np.array([float(v) for v in os.environ.get("FRONT_EYE", f"0.95,-0.62,{TOP + 0.50}").split(",")])
AT = np.array([float(v) for v in os.environ.get("FRONT_AT", f"0.22,0.0,{TOP + 0.06}").split(",")])
CAMS = ("top_cam", "front_cam", "left_cam", "right_cam")


def _matrix_to_quat(m):
    w = np.sqrt(max(0.0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = np.copysign(np.sqrt(max(0.0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2, m[2, 1] - m[1, 2])
    y = np.copysign(np.sqrt(max(0.0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2, m[0, 2] - m[2, 0])
    z = np.copysign(np.sqrt(max(0.0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2, m[1, 0] - m[0, 1])
    q = np.array([x, y, z, w])
    return q / np.linalg.norm(q)


def _look_quat_xyzw(eye, at):
    """World-convention camera (looks along +x, z up) at ``eye`` aimed at ``at``."""
    f = (at - eye) / np.linalg.norm(at - eye)
    left = np.cross([0.0, 0.0, 1.0], f)
    left /= np.linalg.norm(left)
    up = np.cross(f, left)
    return tuple(float(v) for v in _matrix_to_quat(np.column_stack([f, left, up])))


def _patch_cameras(module):
    cls = module.BimanualYamEmbodiment
    if getattr(cls, "_front_cam_patched", False):
        return
    original = cls._camera_cfg

    def camera_cfg(self, height, width, overview):
        import isaaclab.sim as sim_utils
        from isaaclab.sensors import CameraCfg
        from isaaclab_arena.utils.cameras import ArenaCameraCfg
        from yam_arena.embodiment import RENDERER, make_configclass

        base = original(self, height, width, overview)
        fields = [(n, CameraCfg, getattr(base, n)) for n in vars(base) if isinstance(getattr(base, n), CameraCfg)]
        fields.append(("front_cam", CameraCfg, CameraCfg(
            prim_path="{ENV_REGEX_NS}/FrontCam", height=height, width=width, data_types=["rgb"],
            spawn=sim_utils.PinholeCameraCfg(focal_length=16.0, clipping_range=(0.05, 20.0)),
            offset=CameraCfg.OffsetCfg(pos=tuple(float(v) for v in EYE), rot=_look_quat_xyzw(EYE, AT),
                                       convention="world"),
            renderer_cfg=RENDERER)))
        return make_configclass("YamCameraCfgFront", fields, bases=(ArenaCameraCfg,))()

    cls._camera_cfg = camera_cfg
    cls._front_cam_patched = True


_n = [0]


def _save(env):
    scene = env.unwrapped.scene
    for name in CAMS:
        try:
            out = scene[name].data.output["rgb"]
        except KeyError:
            continue
        out = out.torch if hasattr(out, "torch") else out
        np.save(OUT / f"{name}_{_n[0]:05d}.npy", out[0, ..., :3].cpu().numpy().astype(np.uint8))
    _n[0] += 1


def _patch_steps(module):
    cls = module.YamArenaEmbodiment
    if getattr(cls, "_render_views_patched", False):
        return
    task_step, reset = cls._task_step, cls.reset

    def patched_task_step(self):
        out = task_step(self)
        _save(self._env)
        return out

    def patched_reset(self, scene, *, seed=None):
        obs = reset(self, scene, seed=seed)
        _n[0] = 0
        _save(self._env)
        return obs

    cls._task_step, cls.reset = patched_task_step, patched_reset
    cls._render_views_patched = True


_PATCHES = {"yam_arena.embodiment": _patch_cameras, "yam_arena.inspect_embodiment": _patch_steps}


class _Loader(importlib.abc.Loader):
    def __init__(self, loader, patch):
        self.loader, self.patch = loader, patch

    def create_module(self, spec):
        return self.loader.create_module(spec)

    def exec_module(self, module):
        self.loader.exec_module(module)
        self.patch(module)


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname not in _PATCHES:
            return None
        sys.meta_path.remove(self)
        try:
            spec = importlib.util.find_spec(fullname)
        finally:
            sys.meta_path.insert(0, self)
        if spec is not None and spec.loader is not None:
            spec.loader = _Loader(spec.loader, _PATCHES[fullname])
        return spec


for _name, _patch in _PATCHES.items():
    if _name in sys.modules:
        _patch(sys.modules[_name])
if not any(isinstance(f, _Finder) for f in sys.meta_path):
    sys.meta_path.insert(0, _Finder())

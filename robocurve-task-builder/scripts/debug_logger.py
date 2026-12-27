"""Debug wrapper (dev only): runs a task file and logs one CSV row per control step.
    DEBUG_TASK=/path/to/task.py DEBUG_CSV=~/yam-eval/debug.csv inspect-robots run ... -E task=debug_logger.py
Edit row() to print the states that matter for your task. Then: awk -F, 'NR%20==0' $DEBUG_CSV
"""
import importlib.util, os, pathlib, sys
import numpy as np

_p = pathlib.Path(os.environ["DEBUG_TASK"]).resolve(); sys.path.insert(0, str(_p.parent))
_s = importlib.util.spec_from_file_location("debug_task", _p); T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
import parts  # noqa: E402
OBJECTS, SCENE, success = T.OBJECTS, T.SCENE, T.success
demo = getattr(T, "demo", None)
LOG = os.path.expanduser(os.environ.get("DEBUG_CSV", "~/yam-eval/debug.csv"))
_n = [0]; _ENV = {"env": None}


@parts.on_step
def _grab(sim):
    _ENV["env"] = sim.env


def tcps():
    """[(left TCP xyz, finger separation), (right ...)] in world coordinates."""
    env = _ENV["env"]
    if env is None:
        return []
    base = env.unwrapped; origin = base.scene.env_origins[0]; out = []
    for key in ("left_robot", "right_robot"):
        art = base.scene[key]; names = list(art.body_names); data = art.data.body_pos_w
        pos = (getattr(data, "torch", data)[0] - origin).detach().cpu().numpy().astype(np.float64)
        g, a, b = pos[names.index("gripper")], pos[names.index("tip_left")], pos[names.index("tip_right")]
        ax = (a + b) / 2 - g; ax /= np.linalg.norm(ax) + 1e-12
        out.append((g + ax * 0.134, float(np.linalg.norm(a - b))))
    return out


def row(objects, s):
    cols = [_n[0], s]
    for name, st in objects.items():
        cols += [name, *np.round(st.pos, 3)]
        if getattr(st, "joints", None):
            cols += [f"{k}={v:.3f}" for k, v in st.joints.items()]
    for (t, sep) in tcps():
        cols += ["tcp", *np.round(t, 3), round(sep, 3)]
    return ",".join(str(c) for c in cols)


def score(objects):
    s = T.score(objects)
    _n[0] += 1
    with open(LOG, "a") as f:
        f.write(row(objects, s) + "\n")
    return s

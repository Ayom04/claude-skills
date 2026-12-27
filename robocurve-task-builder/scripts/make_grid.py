"""Build the demo video from render_views.py frames: python make_grid.py FRAMES_DIR OUT_DIR [fps] [--singles]

Writes OUT_DIR/demo.mp4 (one video: a 2x2 grid of top, front-3/4, left wrist and right wrist, each labelled) and
setup.png / setup_front.png (reset frames), H.264 yuv420p at high quality (CRF 16). The team submits just this one
video; --singles also writes one video per camera (demo_<cam>.mp4) for checking.
"""

import glob
import pathlib
import subprocess
import sys

import cv2
import numpy as np

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = "ffmpeg"

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SINGLES = "--singles" in sys.argv
sys.argv = [a for a in sys.argv if a != "--singles"]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
out.mkdir(parents=True, exist_ok=True)
CAMS = [("top_cam", "TOP CAM"), ("front_cam", "FRONT-3/4 CAM"), ("left_cam", "LEFT WRIST"), ("right_cam", "RIGHT WRIST")]
frames = {c: sorted(glob.glob(str(src / f"{c}_*.npy"))) for c, _ in CAMS}
n = min(len(v) for v in frames.values())
if n == 0:
    sys.exit(f"no frames in {src}: {[(c, len(v)) for c, v in frames.items()]}")
h, w = np.load(frames["top_cam"][0]).shape[:2]


def label(img, text):
    img = img.copy()
    scale, th = max(h / 720, 0.45), max(1, round(h / 360))
    (tw, tht), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, th)
    pad = round(6 * scale)
    cv2.rectangle(img, (pad, pad), (pad + tw + 2 * pad, pad + tht + 2 * pad), (0, 0, 0), -1)
    cv2.putText(img, text, (2 * pad, pad + tht + pad // 2 + 1), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), th,
                cv2.LINE_AA)
    return img


def writer(path, size):
    return subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
                             "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                             str(path)], stdin=subprocess.PIPE)


grid = writer(out / "demo.mp4", (2 * w, 2 * h))
singles = {c: writer(out / f"demo_{c}.mp4", (w, h)) for c, _ in CAMS} if SINGLES else {}
for i in range(n):
    imgs = {c: np.load(frames[c][i]) for c, _ in CAMS}
    for c in singles:
        singles[c].stdin.write(np.ascontiguousarray(imgs[c]).tobytes())
    tiles = [label(imgs[c], t) for c, t in CAMS]
    grid.stdin.write(np.ascontiguousarray(np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])])).tobytes())
    if i == 0:
        cv2.imwrite(str(out / "setup.png"), cv2.cvtColor(np.load(frames["top_cam"][0]), cv2.COLOR_RGB2BGR))
        cv2.imwrite(str(out / "setup_front.png"), cv2.cvtColor(np.load(frames["front_cam"][0]), cv2.COLOR_RGB2BGR))
for p in [grid, *singles.values()]:
    p.stdin.close()
    p.wait()
print(f"{n} frames at {w}x{h} -> {out}")

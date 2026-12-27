#!/bin/bash
# 1280x704 top-camera setup screenshot on Brev:  bash setup_shot.sh ~/my-task/my_task.py OUT.png
source /data/IsaacLab-Arena/yam.env >/dev/null 2>&1
R=$(mktemp -d)
inspect-robots run --embodiment yam_arena --policy yam_scripted -E task=$1 -E object_jitter=0 -E control_hz=20 \
  -E cam_width=1280 -E cam_height=704 --instruction setup --scorer task_score --max-steps 2 --store-frames --no-prompt \
  --log-dir $R > /dev/null 2>&1
python -c "
import glob, numpy as np; from PIL import Image
a = np.load(sorted(glob.glob('$R/frames/*/*top_cam_000000.npy'))[0]); Image.fromarray(a).save('$2'); print('saved', a.shape)"

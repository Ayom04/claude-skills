#!/bin/bash
# Run the real task and its check variants on Brev:  VARIANTS="full debug nohold backonly" STEPS=900 bash run_set.sh
# full -> $TASK; debug -> debug_logger.py; anything else -> $DEV/v_<name>.py (a wrapper whose demo() edits the real one).
TASK=${TASK:?set TASK=~/my-task/my_task.py}; DEV=${DEV:-$(dirname "$0")}; NAME=$(basename "$TASK" .py)
INSTR=${INSTR:?set INSTR to the task instruction}
source /data/IsaacLab-Arena/yam.env >/dev/null 2>&1
for v in $VARIANTS; do
  R=~/yam-eval/$NAME-check-$v; rm -rf $R; mkdir -p $R
  case $v in full) F=$TASK;; debug) F=$DEV/debug_logger.py; export DEBUG_TASK=$TASK DEBUG_CSV=~/yam-eval/$NAME-debug.csv; rm -f $DEBUG_CSV;; *) F=$DEV/v_$v.py;; esac
  inspect-robots run --embodiment yam_arena --policy yam_scripted -E task=$F -E object_jitter=0 -E control_hz=20 \
    -E cam_width=320 -E cam_height=176 --instruction "$INSTR" --scorer task_score --max-steps ${STEPS:-2400} \
    --no-prompt --log-dir $R > $R/run.log 2>&1
  echo "$v: $(grep -E "task_score|rror" $R/run.log | head -3 | tr -s " " | tr "\n" " ")"
done

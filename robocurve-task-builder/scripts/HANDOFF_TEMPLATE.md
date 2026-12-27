# Handoff: "<TASK TITLE>"

Task folder: `task/`, to go in the repo as `tasks/<task-name>/` (all files, including `parts.py` if used).

## Status

| Item | State |
| --- | --- |
| Scene, scorer, scripted demo | Scripted demo scores **<SCORE> in <STEPS> steps**. |
| Cheat and mistake checks in the simulator | <variant: score; ...> Details in the README. |
| Offline scoring tests | `python task/test_scoring.py`: <N> passed. |
| Demo video, screenshot | Sent separately (not in this zip). |
| **Dream-1 model run** | Not done: needs the team's Dream credentials. |
| Upload and pull request | Not done; needs the registered account and team token. |

## Checklist (official review criteria)

`check_task.py`: <N> FAIL, <N> WARN (<what the warnings were and why they're fine>).

| Criterion | Verdict | Evidence |
| --- | --- | --- |
| Blind review | <PASS/RISK/FAIL> | <no names, paths, logos in text, screenshot, videos> |
| 1. Importance: novel vs board + popular sets, relevant, robotic difficulty, not miniaturised | <> | <closest PRs and how this differs> |
| 2. Construct validity: matches the real job; no unintended strategy scores > 0 | <> | <simplifications; cheats run in sim and their scores> |
| 3. Scoring: simple tools, partial credit, numeric, all outcomes, robust | <> | <> |
| 4. Clarity: every object with type/size/material; reproducible from text + screenshot; ambiguities clarified | <> | <> |
| 5. Feasibility: full score within run limit; safe in the real world | <> | <demo score and steps vs limit> |

**Overall: <submit / submit, risky because ... / don't submit because ...>**

## Review risk

Duplicate check (<DATE>): <closest PRs and how they differ>.
Why it should pass Importance: <the physical difficulty, the real job>.
Weak points a reviewer may raise (all stated in README and `fidelity`): <list>.
My estimate: <honest odds>.

## What's left if you submit

1. **Dream-1 run** on Brev with the Dream credential in `~/.dreamlabs/credentials` (never in the repo):

   ```bash
   source /data/IsaacLab-Arena/yam.env
   inspect-robots run --embodiment yam_arena --policy dream -E task=tasks/<task-name>/<file>.py \
     -E object_jitter=0 -E control_hz=20 -E cam_width=320 -E cam_height=176 --instruction "<INSTRUCTION>" \
     --scorer task_score --max-steps <N> --store-frames --no-prompt --log-dir ~/yam-eval/<task>-dream
   ```

   Make the model-run video the same way as the demo video (all camera views, highest quality: H.264, CRF 16
   or lower, yuv420p, faststart, under 50 MB) and put its score in `task.json` → `"scores"`.

2. **Upload** (team code and token in the environment, never in files):

   ```bash
   python tools/upload_media.py tasks/<task-name> --video model_run.mp4 --demo demo.mp4 --screenshot setup.png
   ```

3. **Pull request** from the team's fork, one task per PR.

## Notes

- Videos and screenshot come separately from this zip.

---
name: robocurve-task-builder
description: Build, test and bundle a simulated robotics task for the Robocurve Benchmarking Program (robocurve/benchmark-tasks, yam_arena / Isaac Lab-Arena on a Brev GPU box). Use when asked to find a new task idea, check it against the repo, build a task file, run the scripted demo and cheat checks, render the four-view demo video, or package a task bundle for the teammate who submits it.
---

# Robocurve task builder

You help a team member build benchmark tasks. **The person you work for does not open pull requests or upload
media.** You build and test the task locally and on the Brev GPU instance, then hand over a zip bundle (task folder +
HANDOFF.md only; the user sends videos separately); the registered teammate runs Dream-1, uploads and opens the PR.
Never commit, push, upload, or open PRs unless explicitly told to. Never put tokens or keys in files.

The repo's `AGENTS.md` / `CLAUDE.md` has the official rules: `task.json` fields, the five review criteria, blind
review. Read it first. This skill adds what was learned the hard way.

**`CHECKLIST.md` (next to this file) is mandatory.** Read it before choosing an idea (Importance), use it while
designing the scorer (Construct validity, Scoring), and before any zip goes out run `scripts/check_task.py` and fill
the Checklist table in HANDOFF.md with a verdict and evidence for every criterion. The teammate has had to redo
tasks that skipped this. If any criterion is FAIL, fix it or tell the user not to send the task.

Scripts are in `scripts/` next to this file. Copy what a task needs into a dev folder (not into the task folder).

## 0. Choose an idea: check the repo FIRST (most tasks die here)

About 2,400 PRs, about 9% accepted. Of recent rejections, ~95% failed **Importance**. The reviewers' recurring flags:
- **"Difficulty isn't robotic"**: the hard part is knowing, reading or deciding something, not the movement.
- **"Variant of / Duplicate of"** another task (same skill, different object).
- **"Egregious simplification"**: the key physics is a software rule (a "warp flag", a counter, a button that
  stands for a bolt). Example: a star-pattern bolt task (#456) was rejected because spring buttons and a software
  warp flag "do not represent threaded fastening, torque application or plate seating".
- **The instruction gives the answer away** (e.g. states the order the robot is meant to work out).

What passes: a real job (paramedic, nurse, technician, cleaner, cook...), where the difficulty is **physical in
this simulator**: two arms doing different things, a sustained hold against a force, threading through a gap,
alignment, compliance. Example accepted pattern: "one arm keeps the head from rolling while the other fits a
cervical collar".

How to check (the repo is public; no GitHub login needed):

```bash
bash scripts/fetch_prs.sh /path/to/scratch          # writes prs.tsv: number, state, merged, title (all PRs)
grep -iE "collar|cervical|neck" /path/to/scratch/prs.tsv
```

Search several synonyms per idea. For any close match, read its review comment (it says why it failed):
`curl -s https://api.github.com/repos/robocurve/benchmark-tasks/issues/<N>/comments`.
Closed without "merged" is usually "Not accepted"; a closed near-match on importance means the idea is dead.
Also check the task board (https://tasks.robocurve.org/board) and popular sets (LIBERO, RoboCasa, BEHAVIOR...).

Before building, ask: is it a core duty of > 500,000 US workers (for "Impact on jobs")? Would the real YAM manage the
real loads? Does the contact geometry need realistic shapes (body parts: use meshes like the accepted manikin
tasks' `yam_mesh.py`, never boxes)? Then: can THIS simulator make the hard part physical? Only rigid boxes and cylinders, hinges,
spring sliders, and loose rigid parts exist (see parts kit below). No threads, no cloth, no fluids, no cable twist,
no real torque. If the difficulty needs those, pick another idea and say so.

**Closed PRs matter too.** A keyword hit on a *closed, unmerged* PR may be a rejection labelled "Not accepted: final"
(the idea is dead, e.g. #168 conveyor roller: "Replicates ability tested by existing bimanual tasks"). For every
same-topic closed PR read its label: `curl -s https://api.github.com/repos/robocurve/benchmark-tasks/issues/N | python3 -c
"import json,sys;print([l['name'] for l in json.load(sys.stdin)['labels']])"`. Then compare the *mechanism* with accepted
tasks, not just the object (a spring-loaded axle = #1847 toilet-roll spindle; plug-and-twist = #175 lamp tube).

**More vetting rules (learned the hard way):**
- The *reverse* of a final-rejected task on the same component counts as the same idea (#1940 remove a swing-away
  footrest killed "refit a footrest"). Wheelchair parts are saturated: #1940, #934, #2327, #2372 all final-rejected.
- Reviewers reject vague job totals: cite evidence that >500k workers do *this exact action* (e.g. it is a named step in
  the nurse-aide skills exam), not just the occupation's size.
- Model a *named real part* with sourced dimensions. A mechanism whose drawings aren't public (latches, spring catches)
  is a stop sign: an invented one fails "construct validity" and "clarity" (#2372, #1940).
- Station table: centre x 0.36, 1.1 x 1.3 m (x -0.19 to 0.91, y +-0.65). Side edges reachable only 15-20 cm high near
  x 0.05-0.30; the far edge is unreachable.
- Without API calls: fetch the PR page `https://github.com/robocurve/benchmark-tasks/pull/N`, strip HTML and grep for
  "Not accepted" to read the label and reasons.
- Read a PR's own task.json without the API: `curl -sL https://github.com/robocurve/benchmark-tasks/pull/N.diff | grep
  '"title"\|"instruction"'`. Search titles by *mechanism verbs* too ("engage at once", "angle ... lower flat",
  "through two bearings", "turn until ... mesh"): most duplicates match on mechanism, not object.
- Industrial / lab / data-centre title-level ideas are saturated as well (#915 card+bracket at once, #1113 shaft through
  bearings, #1900 joint zeroing, #1920 angle-in-lower-flat, #404/#422/#2055 carrier swaps).
- Reviewers also judge Importance against outside benchmarks (BEHAVIOR-1K scrubbing, existing glasses-folding sets).
  Cleaning/scrubbing needs enforced contact, not proximity.
- Healthcare, household, kitchen and childcare title-level ideas are saturated (Nov 2026: ~2,500 PRs). Start from a
  specific real product with an unusual mechanism (like the XCP sensor holder), then check the board.
- Music, sewing and fishing checked (Nov 2026): sparse on the board because reviewers final-reject them on
  Importance: specialist activities, the occupations are under 500k, and they're not familiar firsthand. #1696 capo,
  #1388 clarinet, #1461 flute, #1399 lap steel, #1749 violin rosin, #1699 piano lid, #1496 sewing corner are all
  "Not accepted: final"; #2332 ukulele is "Not accepted". Fishing is the same kind of hobby. Don't build there. Non-medical
  household/workshop/office mechanisms are also saturated at mechanism level (#743/#1969 shims, #1830 sprung-tool
  lock, #2426 key ring, #2220 monitor arm, #1856 utility knife). Read the review comments (curl the PR page,
  td.comment-body) to see *why* a sparse area is sparse.
- Big-occupation sweep (Nov 2026, worker F): the daily actions of the largest US jobs (aides, cooks, janitors, stockers,
  childcare, laborers) are taken too, e.g. wheelchair #1092/#1940, drainage bag #761, hotel pan #1853, fry basket #2263,
  sheet pan #1913, wet-floor sign #1133, pot handle #721, mandoline #1620, reacher #2156/#2201, patty #1452/#2476,
  crutch height #1998 (final: "not relatable, not a 500k core task"). Zero-hit words that remain (walker, cane, denture,
  diaper, microwave, flapper, fob) are zero for a reason: too big for the table, cloth, manikin insertion, or an
  existing ability in new clothes. Reviewer reasons to expect: "primary ability overlaps existing tasks" (#1744 nail
  pull), "oversimplified from the cited context" (#1838 CR2032, #1807 pull chain), "egregious simplification" of a
  real latch (#2034 toilet seat), and miniaturisation (#1335 wiper). A real product's geometry must be modelled
  faithfully, not as blocks.
- Agriculture checked (Nov 2026, worker G): sparse because reviewers final-reject it for "Egregious simplification"
  and "Miniaturization": #1046 planter reset (80 g blocks for heavy clamped row units), #1048 strawberry row (dowels,
  no soil or root plug), #148 seedling thinning (cylinders with no roots or pull-out resistance), #1080 harvest (loose
  ball, no stalk to detach). Plants, soil, roots, udders, ears and liquids can't be modelled here, and tractor gear
  (three-point hitch, PTO yoke #1573, lynch pin #1764) is too heavy or already rejected. Livestock, dairy and
  beekeeping have zero titles for that reason: the tool always acts on soft tissue (ear-tag applicator, elastrator,
  milking cluster) or the parts don't fit the reach (a Langstroth frame must lift ~25 cm clear of its box). Fence and
  gate mechanisms are taken (#484 fence wire, #2173 gate bolt, #2159 carabiner, #1872 bungee, #718 spring hook).
  Near-miss left: cleft graft (hold a split rootstock open, set two scions with bark inset at the edges, release), but
  it is a specialist nursery job (<500k) and "hold a sprung gap open and slide in" was final-rejected as too simple
  (#2279). Don't build agriculture unless the real plant or animal contact is itself rigid at real scale.
- Rigid building/ag hardware lists checked (Nov 2026, ~45 products): nearly all taken (camlock #2136/#1084, flat-face #1832,
  lynch/clevis #1764/#2060, PTO #1573, sprinkler #2005, push-fit #1654/#662, breakers #2501, cam locks #1520, euro hinge #2407,
  track light #2543, scaffold #1935, solar clamps #1144, toggle #1854, fence wire #484/#778). Wire-rope clip ("saddle on live
  run") had no hits but rated low: a rule-only hidden constraint on a fastening task overlaps the accepted threaded tasks
  (compression olive, coupling nut, prop nut). YAM can only turn nuts about the vertical axis, so assemblies whose bolts
  point sideways or must be fitted from below are not buildable.
- GitHub API: 60 unauthenticated calls/hour; fetch_prs.sh uses ~25. Read review comments of the few relevant closed PRs
  before any other bulk search.

## 1. The simulator (yam_arena on Brev)

- SSH: `ssh -o BatchMode=yes <brev-instance>` (the user's Brev instance alias; ask if unknown). On the box always
  `source /data/IsaacLab-Arena/yam.env` first. Copy files with `scp`. Don't `pkill -f` patterns that match your ssh.
- Locally: `python3` (no `python`), no ffmpeg (use `cv2` or ffmpeg on Brev via `imageio_ffmpeg.get_ffmpeg_exe()`).
- Run a trial:
  ```bash
  inspect-robots run --embodiment yam_arena --policy yam_scripted -E task=FILE.py -E object_jitter=0 \
    -E control_hz=20 -E cam_width=320 -E cam_height=176 --instruction "..." --scorer task_score \
    --max-steps 2400 --store-frames --no-prompt --log-dir DIR
  ```
  `--policy dream` needs Dream credentials (`~/.dreamlabs/credentials`), which the shared Brev box does NOT have;
  the teammate does that run. `noop` policy doesn't work with this robot.

### Task file API
`SCENE = "station"`, `OBJECTS = [...]`, `score(objects) -> 0..1`, `success(objects) -> bool` (episode ends after
success holds 1 s), `demo() -> {"left": [Waypoint(duration, pos, finger, label, yaw)], "right": [...]}`.
`from yam_arena.task_file import TABLE_TOP` (`TOP = TABLE_TOP["station"] = 0.7475`), `Box`, `Cylinder` (a mass
makes it free). The module docstring is what agents read: describe the scene there.
World frame: x away from the robot, y to the robot's left, z up; arm bases at (0, ±0.30).
Positions must be plain floats (numpy float64 crashes Warp).

**parts kit** (`scripts/parts.py`, the shared helper from accepted tasks; copy it unchanged into the task
folder): `parts.Part(name, pos, shapes=[parts.box(...), parts.cylinder(..., axis="x")], joints=[parts.Hinge(...),
parts.Slider(...)], mass=None|kg)`. Multi-shape loose parts work. Joint `spring` pulls toward 0 or toward a target
set each step with `@parts.on_step def f(sim): sim.set_target(part, joint, value)`; `sim.states()`, `sim.t`,
`sim.env`. `@parts.on_reset`. PartState has `.joints`, `.links`, `.low/.high`. Jointed links don't collide with
each other within one Part.

### Robot facts (measured)
- Max TCP height for a straight-down grip, cm above the table (left arm; mirror y for the right):
  x 0.10-0.25 and y 0.0-0.30: about 19-22.7; x 0.30: 16.6 at y 0 to 22 at y 0.25; x 0.40: 7 at y 0, 18 at y 0.25;
  x 0.45: 3-14. **Keep the work within about 20 cm of the table, close to the robot.** `scripts/reach_map.py` maps it.
- Yaw 0 closes the fingers along world y; fingers along x: yaw -90° on the left arm, +90° on the right.
  Closed fingertips: about 3 cm along x, 1.2 cm along y at yaw 0. Pads reach 13 mm below the TCP
  (`PAD_TIP_PAST_TCP`). Open finger links are ~48 mm apart.
- Gripper TCP in world: `gripper link pos + axis * 0.134`, axis = from the gripper link to the fingertips' midpoint
  (see `scripts/debug_logger.py`).
- **The arm is very compliant** (~100-200 N/m sideways). It can't hold a stiff position against a moving or pushing
  object; a "still" hold gets carried along. Pressing: aim 8-15 mm into a surface to get a few newtons.
- A gripper can only grip a thin wall or edge it can reach **from above**: a top plate over a wall blocks it.
- **"Hold X still" only works if X is light or already stable.** Probe (realistic 4.5 kg head balanced on a floppy
  3-axis neck): pressing the forehead with closed fingertips *tipped it over* (60 deg roll in 5 s); with a stiffer,
  self-stable neck the hold kept it within 2.5 deg but was no longer needed. A soft arm cannot stabilise a heavy
  unstable body, and faking a weak "pull" to make it work invites "egregious simplification".
- **Tight fits (plug blades, pins: < 0.5 mm clearance)** are feasible but need care: `yam_parts` reports a part's
  `pos` as its **bounding-box centre** (use `state.origin` for the part origin); a gripper can **twist a part 4-5
  deg about the vertical when it closes on it**, which jams an off-centre pin, so log yaw and counter-rotate; use
  realistic friction (metal/plastic ~0.35), small contact offsets (0.5-1 mm) and tapered tips; make the demo
  robust with a small wiggle (spiral of ~0.5 mm) while pressing instead of one exact aim.
- Chained joints (a 3-axis neck, a finger) and smooth anatomical meshes: use the accepted manikin tasks' kits
  (`yam_parts.py`, `yam_joints.py` with `Link(parent=...)`, `yam_mesh.py`; e.g. tasks/take-ear-temperature-on-manikin).
  Hinge limits there are degrees, springs N m/rad.
- A round body pressed on its surface can only be held by friction (forces point through its axis); give it a flat
  face to push on. Anything resting on the table gets the table's friction; lift it 2 mm if it must move freely.

## 2. Build: scorer and demo

- Score: partial credit by stages, numeric thresholds only (cm, degrees, seconds), every outcome covered, no
  score for unintended strategies (dropping, knocking, using a part as a wedge, doing it out of order).
- The module stays loaded across trials: keep scorer state in a dict and recognise a reset by a part jumping
  back to its start position within one step (see the `_new_trial` pattern in finished tasks).
- `success()` should agree with `score()`: read the state, don't advance it.
- Write `test_scoring.py` (offline; stubs yam_arena when not installed; uses `Part.state(...)` for states):
  each stage, near misses either side of each threshold, cheats, reset between trials, `demo()` builds.

## 3. Test on Brev: demo + cheat checks

Use `scripts/run_set.sh` (edit the paths and instruction at the top). Dev files live in `~/<task>-dev/` on Brev.
- `debug`: a wrapper that logs per step (state of key parts, gripper TCPs, score) to CSV
  (`scripts/debug_logger.py`). Read every 20th row; find where the demo goes wrong.
- `full`: the real file must reach 1.0.
- Cheat and mistake variants: wrapper files whose `demo()` edits the real demo (skip a stage, never hold,
  let go midway, wrong order, drop, drag, throw, knock into place, use a part as a wedge). Each must score what
  the README claims. **Every anti-cheat rule in the scorer must be proven by a variant in the simulator**, not
  only by offline tests: e.g. a drop rule based on `lin_vel` passed its offline test but the simulated 5 cm drop
  still scored 1.0, so check what the simulator actually reports before relying on it.
- Iterate until the demo is robust (not on a knife-edge) and every check matches.
- **Stillness: never use the simulator's `lin_vel`** for "still" checks: contact chatter reports 30-70 mm/s on parts
  that are not moving. Compare poses between consecutive control steps (`pose_quiet` in the dental and mallet tasks,
  `at_rest` in the oximeter task). A release check needs the gripper >= 3 cm from the part's *bounding box*, so cheat
  wrappers must move both arms well away (a gripper 8 cm above a forearm it steadied still counted as holding).
- **Closed-loop demos (`cabledemo.py`, `demo_script(ctx)`)** beat open-loop waypoints for small parts: the YAM is
  compliant and sags differently in each pose, so servo the *held part's measured pose* each step (position bias and
  tilt correction, gain about 0.5). But aim at a **frozen target** once you push on a free body: a target computed
  from the live pose of a loose hand/part chases it when it is nudged and pushes it away (runaway). Re-take the
  reference once, after any release that may let it settle.
- Two arms near one small object: the gripper leans with whatever it holds; if the final pose leans toward the
  other arm the wrists collide and drag everything. Pre-tilt the grasp so the gripper ends vertical.
- A tiny item lying flat (5 mm tab, thin ring) slips out of the pads: give it a real-world grip feature (a raised
  finger tab, as aiming rings have) rather than gripping lower.

## 4. Media: four views, highest quality

The team wants **multiple angles (3-4 views) so the action is clear**, exported at the **highest quality**.
`scripts/render_views.py` (dev only, never submitted) runs any task file unchanged, adds a front-3/4 camera,
and saves frames from top, front-3/4, left wrist and right wrist; `scripts/make_grid.py` builds **one video**,
`demo.mp4` (labelled 2x2 grid, 1280x720), plus `setup.png` and `setup_front.png`. The team submits just that one
video (plus the setup screenshot); add `--singles` only if you want per-camera videos for your own checking.
All H.264 CRF 16, preset slow, yuv420p, faststart.

```bash
export RENDER_TASK=~/my-task/my_task.py RENDER_DIR=~/render-frames/my-task
export FRONT_EYE="0.62,0.62,1.18" FRONT_AT="0.24,0.0,0.82"   # pick per task so the key action is visible
inspect-robots run ... -E task=$HOME/<dev>/render_views.py -E cam_width=640 -E cam_height=360 ... (no --store-frames)
python make_grid.py ~/render-frames/my-task ~/my-task-media 20
```
Closed-loop (cabledemo) demos: `RENDER_TASK=$PWD/my_task.py RENDER_DIR=~/frames python render_cable.py
render_views.py ~/render-out MAX_STEPS` from the task folder (render_cable.py runs cabledemo at 640x360).

Look at frames (extract with cv2, view the images) before calling it done: is the key action visible in at
least one view? Move FRONT_EYE if not. For a 1280x704 setup screenshot also run 2 steps with
`-E cam_width=1280 -E cam_height=704 --store-frames` and save the top_cam frame 0 (`scripts/setup_shot.sh`).
Videos must be under 50 MB. Tell the teammate not to send videos through WhatsApp's compression: zip as a file
or Drive link.

## 5. Write task.json and README.md

`task.json`: title, category, keywords, instruction (doesn't give the answer away), context, setup (every
object: type, size, material, position), scoring (numeric, all outcomes), run_limit, reset_notes, fidelity
(honest about what's simplified), scores ("Scripted demo: 1.0; Dream-1 run: TODO"), media (TODO; the upload
script fills it).
README: run commands, mechanism, scoring table, real-world scoring with simple tools, the checks table with real
results, scene table, reset, runtime, approximations. **State every known weakness honestly.**
Blind review: no names, usernames, institutions or paths in the task text or media.

## 6. Bundle: task folder + HANDOFF.md only

First: `python3 scripts/check_task.py <task-folder> [<media-dir>]` must show 0 FAIL, then judge every item in
`CHECKLIST.md` and fill HANDOFF.md's Checklist table.

**The zip holds only `task/` and `HANDOFF.md`: no videos, screenshots, results or dev tools.** The user sends the
videos themselves. Keep the rendered media in `~/Desktop/<task>-media/` (outside the zip) and tell the user where
it is.

`scripts/make_bundle.sh <task-folder> [<media-dir>]` builds `~/Desktop/<task>-bundle/` with `task/` and a
HANDOFF.md from `scripts/HANDOFF_TEMPLATE.md` (fill in every section: status, review risk with the closest PRs,
Dream-1 command, upload, notes), copies media to `~/Desktop/<task>-media/`, runs the offline tests, scans for
identifying strings, checks nothing else slipped in, and zips it. Tell the user plainly: score, checks, honest
acceptance odds, where the videos are, and what's left for the teammate (Dream-1 run, upload, PR).

## Review results for our own submissions (Nov 2026) - read first

Only ONE of ~12 team submissions was accepted: brush a patient's upper denture over a basin (#2998, accepted on
revision after adding real bristle contact force and whole-arch scoring). Everything else: "Not accepted: final".
Reviewer reasons, in order of frequency:
- Custom fixture with no source: sprung trainer finger (#2971), dental holder (#2986), graft trainer (#2970), spreader
  gate (#3011), punnet catch (#3004), bakery bin (#3009). Every key part must be PURCHASABLE (named product) or come with
  fabrication-ready files; the first review asks for this, and the revision round then often goes final on importance.
- Importance, jobs: "not a core task of occupations totalling >500k US workers" (dental holder, mower file, spreader);
  specialist (graft); emergency response is not "regular work" (collar).
- Already-covered ability: snap-fit/spring-clip (downlight #2966); "physical ability too simple" (mallet splint);
  overlaps existing tasks (IV flush #3002).
- Oversimplified vs real context (PV isolator #2999, collar #2967, mower blade as box).
- Contact must be real: cutting with no resisting force (#2994), filing counted without contact (#2993), bristles with
  no force (#2998 first round), latch releasing on any touch (#2999).
- Scorer/writeup mismatch is flagged (e.g. code needs 2 steps where text says any).
What got through: core daily duty of a huge occupation (personal care aides/nursing assistants), real off-the-shelf
object, real contact force, coverage-based scoring.

## Talking to the user

Plain, simple English; the user writes casually. Give a recommendation, not a survey. Be honest about rejection
risk: if a task is more likely rejected than accepted, say so before they spend more time on it.

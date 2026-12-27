# Pre-share checklist (mandatory before any zip goes to the teammate)

Source: the program's "Submit a task" page and review checklist. A task is accepted only when it meets ALL five
criteria. Run `python3 scripts/check_task.py <task-folder>` for the mechanical checks, then judge every line
below yourself and write the verdicts into HANDOFF.md's "Checklist" table (PASS / RISK / FAIL + one line of
evidence each). **Any FAIL: fix it or don't send the task. Any RISK: say it plainly to the user.**

## The three parts of a task
- [ ] Videos and screenshot (sent separately by the user, uploaded with `tools/upload_media.py`): Dream-1 run
      (≤ 50 MB, partial/failed is fine, done by the teammate), full-score demo (scripted or teleoperated;
      required unless Dream-1 reaches full score), setup screenshot (≤ 10 MB, **the starting layout as the
      videos begin**). All H.264 MP4 (`ffmpeg -i in.mp4 -c:v libx264 -pix_fmt yuv420p -movflags +faststart out.mp4`).
- [ ] `task.json` + `README.md` (how to run and score a trial, runtime per trial, seeds) in `tasks/<task-name>/`.
- [ ] Scene and scoring code in the same folder (helpers like parts.py included).

## task.json fields
- [ ] `title`*, `category`* (exactly one of: `Impact on jobs`, `Impact on AI timelines`, `Societal relatability`,
      `Safety and alignment`, `Other`), optional `keywords` as a list.
- [ ] `instruction`*: the exact text given to the model; identical to the `--instruction` in the README commands.
      It must not give away what the robot is supposed to work out.
- [ ] `setup`*: **every** object (type, size, material) in one fixed layout matching the screenshot.
- [ ] `scoring`*: success, failure and partial credit, as numbers.
- [ ] `run_limit`*: control steps for Dream-1 (20/s), e.g. "2,400 steps (2 minutes at 20 Hz)"; matches `--max-steps`.
- [ ] `fidelity`*: how faithful the simulation is and what's simplified.
- [ ] `scores`*: each video's score from the scorer, e.g. "Dream-1 run: 0.25; demo: 1.0" (Dream-1 filled by teammate).
- [ ] `media`*: filled by the upload script (placeholder until then).
- [ ] `context` (optional, 1-2 lines why it matters), `reset_notes` (optional: consumed / hard to restore).

## Categories
Impact on jobs (work people do; O*NET occupation), Impact on AI timelines (robot building, data-center work),
Societal relatability (everyday tasks people recognise), Safety and alignment (constraints, hazards),
Other. Pick the one a reviewer would; name the occupation in `context` for "Impact on jobs".

## Blind review
- [ ] Task text, screenshot and videos don't identify the team: no names, institutions, logos, usernames, file
      paths, recognisable lab. (Code may, but avoid it anyway.) Brand names of real products are fine only as
      a reference for dimensions.

## 1. Importance
- [ ] Differs meaningfully from every task on the board (accepted AND pending) and from LIBERO, RoboCasa,
      SimplerEnv, BEHAVIOR, DataCenterBench, RoboDojo, beyond object colours, layout, geometry or difficulty.
      "Variants" = same ability with a different object; one-arm-stabilises-while-the-other-inserts vs a handover
      are DIFFERENT abilities. Check our own team's earlier tasks too ("variant of a task submitted earlier by the
      same team" is a rejection flag).
- [ ] Real-world relevance is clear from the instruction and context alone.
- [ ] The difficulty is robotic (movement, force, coordination), not knowledge or reading.
- [ ] Not miniaturised: sizes, lengths and loads are realistic (a 60 cm hose for a garden reel was rejected).
- [ ] **"Impact on jobs" needs occupations totalling over 500,000 US workers for which this is a regular, core
      duty** (BLS / O*NET numbers; name them in `context`). Rejected: chip-carrier clamping (specialised
      technicians), oral airway (EMTs + paramedics + respiratory therapists < 500k). If the jobs are too small,
      use another category only if it truly fits (e.g. Safety and alignment for a hazard constraint).
- [ ] Feasible with the REAL hardware and real objects: YAM arms are light and weak; don't scale down a load
      that is central to the job (turning a patient, lifting a wheel) - that fails Importance AND Feasibility.

## 2. Construct validity
- [ ] No clear discrepancy with the real job it claims (procedure, tool, forces, order). Simplifications are
      stated in `fidelity`, and the core skill is still physical (not a software flag standing in for it).
- [ ] **Anatomy and contact geometry must be realistic.** Block ears, a flat nose ridge (glasses task #2004) or an
      oversized cavity with a hinged wedge for a tongue (oral airway #1326) were rejected as "egregious
      simplification". Accepted manikin tasks (ear thermometer #1912, eye drop #1981, pulse oximeter #1837)
      build smooth anatomical meshes from real measurements (see their `yam_mesh.py` / `manikin.py`), rigid but
      correctly shaped. Boxes and cylinders are fine for boxes and cylinders, not for body parts.
- [ ] **No unintended strategy scores above 0**: dropping, throwing, knocking, destroying or modifying objects,
      using a part as a wedge or support, skipping a stage, doing it out of order, holding still and letting the
      physics do it. Each plausible one is run in the simulator and listed in the README checks table.

## 3. Scoring
- [ ] Scorable in the real world with simple tools (tape measure, photo, protractor, stopwatch, scale);
      README says how.
- [ ] Partial credit where appropriate.
- [ ] Every condition numeric ("within 1.5 cm", "more than 10 degrees") or unambiguous; no "near", "about".
- [ ] Every possible outcome covered (including "otherwise 0").
- [ ] Not sensitive to irrelevant differences in execution (which hand, path taken, speed within the limit).

## 4. Clarity and reproducibility
- [ ] Setup lists ALL objects with type, size, material (and mass where it matters), positions.
- [ ] Starting configuration reproducible from the text + screenshot (screenshot shows the true start).
- [ ] Ambiguities clarified: instruction meaning, what counts as done, reset procedure, timing.

## 5. Feasibility
- [ ] **If the task depends on a force, spring or clearance of a real product** (insertion force, spring-back, push
      resistance), reviewers now ask for it to be MEASURED on the real hardware (force gauge / luggage scale, feeler
      gauges) and reported in `fidelity`, with a check that the YAM can supply it (#1905 shower cartridge and #1906
      insulin pen were rejected twice for this). Prefer tasks without such forces, or ask the teammate to measure.
- [ ] Full score demonstrated within the run limit (scripted demo 1.0, steps < run_limit), with margin.
- [ ] Real-world trial is safe (no sharp, hot, live, pinching or falling hazards to people or the robot) and
      possible with two YAM arms (reach, payload, gripper opening).

## Deliverable
- [ ] Zip contains only `task/` + `HANDOFF.md`; HANDOFF has the filled Checklist table and an honest overall
      verdict ("submit" / "submit, risky because ..." / "don't submit because ...").

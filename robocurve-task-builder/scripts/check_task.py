"""Mechanical pre-share checks for a Robocurve task folder:  python3 check_task.py TASK_DIR [MEDIA_DIR]

Covers what a script can check (fields, category, instruction/README consistency, numbers, vague wording,
identifying strings, tests, media format and sizes). The judgement items in CHECKLIST.md still need you.
Exit code 1 if anything FAILs.
"""

import getpass
import json
import pathlib
import re
import subprocess
import sys

REQUIRED = ["title", "category", "instruction", "setup", "scoring", "run_limit", "fidelity", "scores", "media"]
CATEGORIES = {"Impact on jobs", "Impact on AI timelines", "Societal relatability", "Safety and alignment", "Other"}
VAGUE = r"\b(near|nearly|about|around|roughly|approximately|close to|mostly|some|a bit|enough|properly|well)\b"
IDENT = [getpass.getuser(), "/home/", "/Users/", "@gmail", "@yahoo", "C:\\\\"]

results = []


def report(level, msg):
    results.append((level, msg))


def main():
    task = pathlib.Path(sys.argv[1]).resolve()
    media = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
    tj, readme = task / "task.json", task / "README.md"
    for f in (tj, readme):
        if not f.exists():
            report("FAIL", f"missing {f.name}")
    if not tj.exists():
        return
    try:
        d = json.loads(tj.read_text())
    except json.JSONDecodeError as e:
        report("FAIL", f"task.json is not valid JSON: {e}")
        return
    for k in REQUIRED:
        if not str(d.get(k, "")).strip():
            report("FAIL", f"task.json: required field '{k}' missing or empty")
    for k, v in d.items():
        if k not in ("scores", "media") and isinstance(v, str) and "TODO" in v:
            report("FAIL", f"task.json: '{k}' still has a TODO")
    if "TODO" in str(d.get("scores", "")):
        report("INFO", "scores: Dream-1 score still TODO (the teammate fills it after the Dream-1 run)")
    if d.get("category") not in CATEGORIES:
        report("FAIL", f"category {d.get('category')!r} is not one of {sorted(CATEGORIES)}")
    if "keywords" in d and not (isinstance(d["keywords"], list) and all(isinstance(x, str) for x in d["keywords"])):
        report("FAIL", "keywords must be a list of strings")
    for k in ("context",):
        if k in d and len(re.findall(r"[.;]\s", d[k] + " ")) > 3:
            report("WARN", f"'{k}' should be 1-2 lines")
    for k in ("scoring", "setup"):
        for m in sorted(set(re.findall(VAGUE, d.get(k, ""), flags=re.I))):
            report("WARN", f"{k}: vague word '{m}' - make it numeric or unambiguous")
    if not re.search(r"\b(otherwise|else)\b.*\b0\b|\b0\b[^.]*\botherwise\b|Otherwise 0", d.get("scoring", ""), re.I):
        report("WARN", "scoring: no explicit 'otherwise 0' - are all outcomes covered?")
    if not re.search(r"\d", d.get("scoring", "")):
        report("FAIL", "scoring has no numbers")
    setup = d.get("setup", "")
    if len(re.findall(r"\d+(\.\d+)?\s*(cm|mm|m\b|g\b|kg)", setup)) < 3:
        report("WARN", "setup: few sizes/masses - every object needs type, size, material")
    steps = re.search(r"([\d,]+)\s*steps", d.get("run_limit", ""))
    rl = int(steps.group(1).replace(",", "")) if steps else None
    if rl is None:
        report("FAIL", "run_limit has no '<N> steps'")

    if readme.exists():
        r = readme.read_text()
        instr = d.get("instruction", "")
        quoted = re.findall(r'--instruction\s+"([^"]*)"', r)
        if not quoted:
            report("FAIL", "README: no inspect-robots command with --instruction")
        elif any(q != instr for q in quoted):
            report("FAIL", "README --instruction differs from task.json instruction")
        for ms in re.findall(r"--max-steps\s+(\d+)", r):
            if rl and int(ms) != rl:
                report("FAIL", f"README --max-steps {ms} != run_limit {rl}")
        if not re.search(r"runtime", r, re.I):
            report("FAIL", "README: no runtime per trial")
        if not re.search(r"seed", r, re.I):
            report("FAIL", "README: no seeds note")
        if not re.search(r"real.world scor", r, re.I):
            report("WARN", "README: no real-world scoring section (simple tools)")
        if not re.search(r"\| *Run *\|", r):
            report("WARN", "README: no checks table of simulator runs (demo + unintended strategies)")
        if re.search(r"\bTODO\b|CHECKS|SECONDS|<[A-Z_ ]+>", r):
            report("FAIL", "README still has placeholders")
        demo = re.search(r"(\d[\d,]*) steps", r[r.lower().find("runtime"):] if "runtime" in r.lower() else "")
        if demo and rl and int(demo.group(1).replace(",", "")) >= rl:
            report("FAIL", f"demo needs {demo.group(1)} steps, not within run_limit {rl}")

    for f in sorted(task.rglob("*")):
        if f.is_file() and f.suffix in (".py", ".json", ".md", ".txt", ".yaml", ".yml", ".usd", ".usda"):
            text = f.read_text(errors="ignore")
            for s in IDENT:
                if s and s in text:
                    report("FAIL" if f.suffix in (".json", ".md") else "WARN",
                           f"{f.relative_to(task)}: identifying string {s!r} (blind review)")
        if f.name == "__pycache__" or f.suffix == ".pyc":
            report("WARN", f"remove {f.relative_to(task)}")
    if not list(task.glob("*.py")):
        report("FAIL", "no scene/scoring code in the folder")
    for t in sorted(task.glob("test_*.py")):
        p = subprocess.run([sys.executable, str(t)], capture_output=True, text=True, cwd=task)
        report("PASS" if p.returncode == 0 else "FAIL", f"{t.name}: {(p.stdout or p.stderr).strip().splitlines()[-1:]}")

    if media:
        for v in sorted(media.glob("*.mp4")):
            size = v.stat().st_size
            if size > 50 * 2**20:
                report("FAIL", f"{v.name}: {size / 2**20:.1f} MB > 50 MB")
            try:
                import cv2
                cap = cv2.VideoCapture(str(v))
                fourcc = int(cap.get(cv2.CAP_PROP_FOURCC)).to_bytes(4, "little").decode(errors="ignore")
                if fourcc.lower() not in ("avc1", "h264"):
                    report("FAIL", f"{v.name}: codec {fourcc!r}, must be H.264")
            except ImportError:
                pass
        for png in sorted(media.glob("setup*.png")):
            if png.stat().st_size > 10 * 2**20:
                report("FAIL", f"{png.name} > 10 MB")


if __name__ == "__main__":
    main()
    order = {"FAIL": 0, "WARN": 1, "INFO": 2, "PASS": 3}
    for level, msg in sorted(results, key=lambda r: order[r[0]]):
        print(f"{level:5} {msg}")
    fails = sum(1 for lv, _ in results if lv == "FAIL")
    print(f"\n{fails} FAIL, {sum(1 for lv, _ in results if lv == 'WARN')} WARN. "
          "Now judge every item in CHECKLIST.md and fill HANDOFF.md's Checklist table.")
    sys.exit(1 if fails else 0)

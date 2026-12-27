#!/bin/bash
# Build ~/Desktop/<task>-bundle.zip with ONLY the task folder and HANDOFF.md (no videos, no results, no dev tools):
#   bash make_bundle.sh TASK_DIR [MEDIA_DIR]
# The user sends the videos separately. If MEDIA_DIR is given it is copied to ~/Desktop/<task>-media/ (not zipped).
# Fill in ~/Desktop/<task>-bundle/HANDOFF.md (created from the template if missing) and run this again to re-zip.
set -e
TASK=$(realpath "$1"); NAME=$(basename "$TASK"); HERE=$(dirname "$(realpath "$0")"); B=~/Desktop/$NAME-bundle
mkdir -p "$B/task"; rm -rf "$B/task"/*
(cd "$TASK" && find . -type f ! -path "*/__pycache__/*" ! -name "*.pyc" -exec cp --parents {} "$B/task/" \;)
[ -f "$B/HANDOFF.md" ] || cp "$HERE/HANDOFF_TEMPLATE.md" "$B/HANDOFF.md"
if [ -n "$2" ]; then mkdir -p ~/Desktop/"$NAME-media"; cp "$2"/* ~/Desktop/"$NAME-media"/; fi
for t in "$B"/task/test_*.py; do [ -f "$t" ] && { (cd "$B/task" && python3 "$(basename "$t")") || echo "!! $(basename "$t") did not pass here (if it needs yam_arena, run it on Brev and say so in HANDOFF)"; }; done
find "$B/task" -name "__pycache__" -prune -exec rm -rf {} +
if grep -rniE "$(whoami)|/home/|@gmail|@yahoo|token=|api[_-]?key" "$B/task" "$B/HANDOFF.md" | grep -v "never in files\|never in the repo"; then
  echo "!! identifying or secret-looking strings above: fix before sending"; fi
grep -n "<[A-Z ]*>" "$B/HANDOFF.md" && echo "!! HANDOFF.md still has template placeholders"
ls "$B" | grep -vxE "task|HANDOFF.md" && echo "!! extra files in the bundle: only task/ and HANDOFF.md belong there"
cd ~/Desktop && rm -f "$NAME-bundle.zip" && python3 -c "import shutil;shutil.make_archive('$NAME-bundle','zip','.','$NAME-bundle')"
ls -la ~/Desktop/"$NAME-bundle.zip"

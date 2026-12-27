#!/bin/bash
# Download every PR title of robocurve/benchmark-tasks (public, no login): bash fetch_prs.sh OUT_DIR
# Writes OUT_DIR/prs.tsv: number <tab> state <tab> merged|- <tab> title. Uses ~25 of the 60 unauthenticated API calls/hour.
set -e
OUT=${1:-.}; mkdir -p "$OUT"; : > "$OUT/prs.tsv"
for p in $(seq 1 60); do
  for try in 1 2 3; do
    curl -s --max-time 180 "https://api.github.com/repos/robocurve/benchmark-tasks/pulls?state=all&per_page=100&page=$p" > "$OUT/page.json"
    python3 -c "import json;json.load(open('$OUT/page.json'))" 2>/dev/null && break
    echo "page $p: retry $try" >&2
  done
  n=$(python3 - "$OUT/page.json" <<'PY' | tee -a "$OUT/prs.tsv" | wc -l
import json, sys
d = json.load(open(sys.argv[1]))
if isinstance(d, dict):
    sys.exit("API error: " + str(d.get("message")))
for i in d:
    print("%d\t%s\t%s\t%s" % (i["number"], i["state"], "merged" if i.get("merged_at") else "-", i["title"].replace("\t", " ")))
PY
)
  [ "$n" -lt 100 ] && break
done
sort -un "$OUT/prs.tsv" -o "$OUT/prs.tsv"
echo "$(wc -l < "$OUT/prs.tsv") PRs, $(awk -F'\t' '$3=="merged"' "$OUT/prs.tsv" | wc -l) accepted -> $OUT/prs.tsv"

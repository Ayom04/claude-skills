#!/bin/bash
# Keeps Claude Code skills the same on every laptop. Safe to run more than once.
# Lives in the top folder of your claude-skills repo.

# Skills made by other people: git address | folder inside that repo | skill name
OTHERS='
https://github.com/janestreet/agent_skills.git|socratic-tutor|socratic-tutor
https://github.com/AminBlg/SimpleEnglish.git|skills/simple-english|simple-english
'

main() {
  export PATH="$PATH:/usr/local/bin:/opt/homebrew/bin" GIT_TERMINAL_PROMPT=0
  REPO="$(cd "$(dirname "$0")" && pwd -P)"
  CACHE="$HOME/agent-skills"
  mkdir -p "$HOME/.claude/skills" "$CACHE"
  SKILLS="$(cd "$HOME/.claude/skills" && pwd -P)"
  command -v git >/dev/null || { echo "Install git first."; exit 1; }

  # 1. Your own skills
  git -C "$REPO" pull -q --ff-only || echo "Could not update your repo. Check for unpushed changes or sign-in."
  if [ "$REPO" != "$SKILLS" ]; then
    for f in "$REPO"/*/SKILL.md; do
      [ -f "$f" ] && link "$(dirname "$f")" "$(basename "$(dirname "$f")")"
    done
  fi

  # 2. Other people's skills
  while IFS='|' read -r url sub name; do
    [ -n "$url" ] || continue
    if [ -f "$REPO/$name/SKILL.md" ] && [ ! -L "$REPO/$name" ]; then
      echo "$name: using the copy in your own repo."; continue
    fi
    dir="$CACHE/upstream-$name"
    if [ -d "$dir/.git" ]; then git -C "$dir" pull -q --ff-only </dev/null || echo "$name: could not update."
    else git clone -q "$url" "$dir" </dev/null || { echo "$name: could not download."; continue; }; fi
    [ -f "$dir/$sub/SKILL.md" ] && link "$dir/$sub" "$name"
    if [ "$REPO" = "$SKILLS" ]; then # keep these links out of your commits
      grep -qxF "/$name" "$REPO/.git/info/exclude" 2>/dev/null || { mkdir -p "$REPO/.git/info"; echo "/$name" >> "$REPO/.git/info/exclude"; }
    fi
  done <<< "$OTHERS"

  # 3. Remove links to skills that were deleted from the repos
  for l in "$SKILLS"/*; do
    if [ -L "$l" ] && [ ! -e "$l" ]; then
      case "$(readlink "$l")" in "$REPO"/*|"$CACHE"/*) rm "$l";; esac
    fi
  done

  # 4. Run this every hour (replaces the earlier hourly job)
  JOB="0 * * * * bash \"$REPO/sync.sh\" >/dev/null 2>&1 # agent-skills-update"
  if ! crontab -l 2>/dev/null | grep -qxF "$JOB"; then
    { crontab -l 2>/dev/null | grep -v 'agent-skills.*pull' | grep -v '# agent-skills-update'; echo "$JOB"; } | crontab - \
      && echo "Hourly update is on." || echo "Could not set the hourly update."
  fi
  echo "Skills ready:"; ls "$SKILLS"
}

link() { # source, name
  t="$SKILLS/$2"
  if [ -e "$t" ] && [ ! -L "$t" ]; then
    if diff -rq "$1" "$t" >/dev/null; then
      mkdir -p "$HOME/.claude/skills-backup"
      mv "$t" "$HOME/.claude/skills-backup/$2-$(date +%Y%m%d%H%M%S)"
    else
      echo "$2: this laptop has a different version, so it was left alone. Compare it with $1"; return
    fi
  fi
  ln -sfn "$1" "$t"
}

main "$@"; exit

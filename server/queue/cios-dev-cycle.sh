#!/bin/bash
# One CIOS dev-queue cycle: flock, low priority, memory cap. Cron: every 2 h.
set -uo pipefail
export PATH="/usr/local/bin:/usr/bin:/bin:$HOME/cios/bin"
export TZ=America/New_York
Q="$HOME/cios/queue"
mkdir -p "$Q/runs"
exec 9>"$Q/cycle.lock"
if ! flock -n 9; then echo "$(date '+%F %T %Z') cycle already running; exit"; exit 0; fi
# Do not overlap with lang-sync (it also builds and pushes).
if [ -z "${CQ_IGNORE_LANGSYNC:-}" ] && pgrep -f "cios/bin/lang-sync.sh" >/dev/null; then echo "$(date '+%F %T %Z') lang-sync running; skip"; exit 0; fi
# Load guard: skip when the t3.micro is already busy (logged every skip).
GUARD="$HOME/cios/bin/cios-load-guard"
if [ -x "$GUARD" ]; then
  _g="$("$GUARD")" || { echo "$(date '+%F %T %Z') $_g"; exit 0; }
  echo "$(date '+%F %T %Z') $_g"
fi
ulimit -v 2500000          # 2.4 GB address-space cap per process tree
renice -n 15 $$ >/dev/null 2>&1
ionice -c 2 -n 7 -p $$ >/dev/null 2>&1
# Output is also kept in a temp file so a crash right after a self-improve
# promotion can be detected and the promoted script restored.
_out="$(mktemp /tmp/cios-cycle-out.XXXXXX)"
nice -n 15 python3 "$Q/worker.py" "$@" 2>&1 | tee "$_out"
_rc=${PIPESTATUS[0]}
SI="$HOME/cios/bin/cios-self-improve"
[ -x "$SI" ] && python3 "$SI" --post-cycle-check "$_out" "$_rc"
# Cheap error-learning loop: cluster log errors, update the playbook, append lessons.
LEARN="$HOME/cios/bin/cios-error-learn"
if [ -x "$LEARN" ]; then
  /usr/bin/nice -n 15 /usr/bin/ionice -c 2 -n 7 /usr/bin/timeout 45 python3 "$LEARN" --cycle || true
fi
rm -f "$_out"
# Keep the last 40 run dirs only.
ls -1dt "$Q"/runs/20* 2>/dev/null | tail -n +41 | xargs -r rm -rf

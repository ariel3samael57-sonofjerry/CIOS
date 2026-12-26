#!/bin/bash
# Ubuntu language refresh. EC2 lang-sync is the only publisher (GitHub + Drive upload).
# This host never pushes to GitHub and never opens a PR. No pushes before Dec 1
# (and not after, unless this policy is changed): EC2 already owns that path.
# Ubuntu only: take a local lock, then optionally pull newer files from Drive
# additively into /root/cios/languages (rclone copy --update, no deletes).
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$OUT/lang-sync/ubuntu-lang-sync.lock"
mkdir -p "$OUT/lang-sync"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

LOG="$OUT/lang-sync/ubuntu-lang-sync.log"
LANG_ROOT="$CIOS/languages"
DRIVE_REMOTE="${DRIVE_REMOTE:-gdrive:Programming Languages}"
mkdir -p "$LANG_ROOT" "$(dirname "$LOG")"
log_l() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

if ! disk_guard 85 ubuntu-lang-sync; then
  exit 0
fi

# Refuse to do anything that looks like a GitHub publish, even if called wrongly.
if [ "${LANG_SYNC_ALLOW_PUSH:-}" = "1" ]; then
  log_l "refusing LANG_SYNC_ALLOW_PUSH: Ubuntu is not the language publisher"
  exit 2
fi

log_l "ubuntu lang-sync start (no GitHub, EC2 is primary). remote=$DRIVE_REMOTE"

if [ ! -x "$RCLONE" ]; then
  log_l "rclone missing; EC2 lang-sync still covers publishing. Nothing pulled."
  exit 0
fi

# Read-only listing first so a Drive outage is obvious.
if ! "$RCLONE" lsf "$DRIVE_REMOTE" --max-depth 1 --retries 2 >>"$LOG" 2>&1; then
  log_l "could not list $DRIVE_REMOTE; leaving local languages unchanged"
  exit 1
fi

# Do not fill the disk. If the Drive tree is large, report size only and
# leave publishing to EC2.
size_line="$("$RCLONE" size "$DRIVE_REMOTE" --json --retries 2 2>/dev/null || true)"
bytes="$(printf '%s' "$size_line" | python3 -c "import sys,json
s=sys.stdin.read().strip()
try:
    print(int(json.loads(s).get('bytes') or 0))
except Exception:
    print(0)
" 2>/dev/null || echo 0)"
avail_bytes="$(df -B1 --output=avail / | tail -1 | tr -dc 0-9)"
# Cap: skip a pull over 2 GiB, or if it would leave less than 8 GiB free.
if [ "${bytes:-0}" -gt $((2 * 1024 * 1024 * 1024)) ]; then
  log_l "Drive tree is ${bytes} bytes (>2 GiB). Not pulling; EC2 remains the publisher. Size report only."
  exit 0
fi
if [ -n "$avail_bytes" ] && [ "$avail_bytes" -lt $((8 * 1024 * 1024 * 1024)) ]; then
  log_l "only ${avail_bytes} bytes free on /; skipping Drive pull to protect disk"
  exit 0
fi
if [ "${bytes:-0}" -gt 0 ] && [ -n "$avail_bytes" ] && [ $((avail_bytes - bytes)) -lt $((8 * 1024 * 1024 * 1024)) ]; then
  log_l "pull of ${bytes} bytes would leave too little free space; skipping"
  exit 0
fi

# Additive / update-only pull. Never --delete, never --sync, never secrets.
# --update: only replace a local file if the Drive copy is newer.
if "$RCLONE" copy "$DRIVE_REMOTE" "$LANG_ROOT" \
    --update \
    --retries 2 \
    --exclude '.env' --exclude '.env.*' --exclude '*.pem' --exclude '*.key' \
    --exclude '*secret*' --exclude '*credential*' --exclude '*token*' \
    --exclude 'id_rsa*' --exclude 'id_ed25519*' --exclude '.git-credentials' \
    --exclude 'github_token' --exclude '.git/**' \
    >>"$LOG" 2>&1; then
  log_l "Drive pull into $LANG_ROOT finished (update-only, no deletes, no GitHub)"
  rc=0
else
  rc=$?
  log_l "Drive pull failed (exit $rc); local tree left as-is"
fi
# Last-run record for the daily summary (mirrors EC2 lang-sync's file).
{
  echo "# Ubuntu lang-sync last run"
  echo
  echo "Last run: $(date '+%Y-%m-%d %H:%M %Z')"
  if [ "$rc" = 0 ]; then echo "Result: ok (Drive pull, update-only)"; else echo "Result: failed (exit $rc)"; fi
} > "$OUT/lang_sync_last_run.md"
exit "$rc"

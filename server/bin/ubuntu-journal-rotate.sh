#!/bin/bash
# Rotate and compress large CIOS logs on Ubuntu. Also archives already-rotated
# Kraken paper-bot journals (bot moved to Ubuntu 2026-11-27).
# Never touches .env, keys, queue.db. Never stops or starts the bot.
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/ubuntu-journal-rotate.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

LOG="$OUT/admin/ubuntu-journal-rotate.log"
mkdir -p "$(dirname "$LOG")"
log_j() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

if ! disk_guard 85 ubuntu-journal-rotate; then
  exit 0
fi

# Compress text logs under ~/cios/out that are over 8 MiB and not already gzipped.
# Leave the newest live log in place if it is still being written: copy+truncate
# only for files named *.log and larger than 32 MiB.
rotated=0
compressed=0
while IFS= read -r -d '' f; do
  base="$(basename "$f")"
  case "$base" in
    *.gz|*.xz|*.zip) continue ;;
    .env|.env.*|*.pem|*.key|*secret*|*credential*|*token*|queue.db) continue ;;
  esac
  # skip tiny files
  sz=$(stat -c %s "$f" 2>/dev/null || echo 0)
  if [ "${sz:-0}" -lt $((8 * 1024 * 1024)) ]; then
    continue
  fi
  if [ "${sz:-0}" -ge $((32 * 1024 * 1024)) ] && [[ "$base" == *.log ]]; then
    stamp=$(date '+%Y%m%d-%H%M%S')
    dest="${f}.${stamp}"
    if cp -p -- "$f" "$dest" && : > "$f"; then
      gzip -9 -f -- "$dest" && { log_j "rotated $(basename "$f") -> $(basename "$dest").gz"; rotated=$((rotated + 1)); } \
        || log_j "gzip failed for $dest (original log truncated; copy kept)"
    else
      log_j "could not rotate $f"
    fi
    continue
  fi
  if gzip -9 -f -- "$f"; then
    log_j "compressed $(basename "$f") ($sz bytes)"
    compressed=$((compressed + 1))
  fi
done < <(find "$OUT" -type f \( -name '*.log' -o -name '*.txt' \) ! -name '*.gz' -print0)

# Keep systemd journals modest. Current use is small; this is a cap, not a wipe.
if command -v journalctl >/dev/null 2>&1; then
  journalctl --vacuum-size=200M >>"$LOG" 2>&1 || true
fi

# Drop very old queue run dirs (cycle already keeps the last 40; this is a date cap).
pruned_runs=0
if [ -d "$CIOS/queue/runs" ]; then
  while IFS= read -r -d '' d; do
    rm -rf -- "$d" && pruned_runs=$((pruned_runs + 1))
  done < <(find "$CIOS/queue/runs" -mindepth 1 -maxdepth 1 -type d -name '20*' -mtime +21 -print0)
fi

# Archive already-rotated Kraken paper-bot journals. The live file
# data/journal.jsonl rotates in-process at 100 MiB; this only archives
# journal-*.jsonl leftovers. Never touches .env or keys.
kraken_archived=0
BOT_DIR="/root/cios/krakenbot"
BOT_DEST="/root/cios/backups"
mkdir -p "$BOT_DEST"
shopt -s nullglob
for f in "$BOT_DIR/data"/journal-*.jsonl; do
  base=$(basename "$f" .jsonl)
  out="$BOT_DEST/krakenbot-${base}.jsonl.gz"
  if [ -f "$out" ]; then
    out="$BOT_DEST/krakenbot-${base}-$(date -u +%H%M%S).jsonl.gz"
  fi
  gzip -9 -c "$f" > "$out.tmp"
  if ! gzip -t "$out.tmp"; then
    log_j "gzip -t failed for $f; leaving original"
    rm -f "$out.tmp"
    continue
  fi
  orig=$(wc -l < "$f")
  new=$(gzip -dc "$out.tmp" | wc -l)
  if [ "$orig" -ne "$new" ]; then
    log_j "line count mismatch $f ($orig vs $new); leaving original"
    rm -f "$out.tmp"
    continue
  fi
  mv "$out.tmp" "$out"
  rm -f "$f"
  log_j "archived $f -> $out ($orig lines)"
  kraken_archived=$((kraken_archived + 1))
done
shopt -u nullglob

log_j "ubuntu journal-rotate done: rotated=$rotated compressed=$compressed pruned_runs=$pruned_runs kraken_archived=$kraken_archived"
exit 0

#!/bin/bash
# Compress already-rotated krakenbot journals into ~/cios/backups.
# The live file data/journal.jsonl is rotated in-process at 100 MiB; this
# script only archives journal-*.jsonl leftovers. Never touches .env or keys.
# Never stops or starts the bot.
set -u
BOT=/home/ec2-user/kraken-ai-spot-bot-full-integration-1.0.0
DEST=/home/ec2-user/cios/backups
mkdir -p "$DEST"
USE=$(df --output=pcent / | tail -1 | tr -dc 0-9)
if [ "${USE:-0}" -gt 85 ]; then
  echo "$(date -u +%FT%TZ) skip: disk ${USE}% full"
  exit 0
fi
shopt -s nullglob
found=0
for f in "$BOT/data"/journal-*.jsonl; do
  found=1
  base=$(basename "$f" .jsonl)
  out="$DEST/krakenbot-${base}.jsonl.gz"
  if [ -f "$out" ]; then
    out="$DEST/krakenbot-${base}-$(date -u +%H%M%S).jsonl.gz"
  fi
  gzip -9 -c "$f" > "$out.tmp"
  if ! gzip -t "$out.tmp"; then
    echo "$(date -u +%FT%TZ) gzip -t failed for $f; leaving original"
    rm -f "$out.tmp"
    continue
  fi
  orig=$(wc -l < "$f")
  new=$(gzip -dc "$out.tmp" | wc -l)
  if [ "$orig" -ne "$new" ]; then
    echo "$(date -u +%FT%TZ) line count mismatch $f ($orig vs $new); leaving original"
    rm -f "$out.tmp"
    continue
  fi
  mv "$out.tmp" "$out"
  rm -f "$f"
  echo "$(date -u +%FT%TZ) archived $f -> $out ($orig lines, $(stat -c %s "$out") bytes)"
done
if [ "$found" -eq 0 ]; then
  echo "$(date -u +%FT%TZ) nothing to archive"
fi

#!/bin/bash
# CIOS krakenbot evolution on Ubuntu (PAPER ONLY). Cron: 00:15/06:15/12:15/18:15 ET
# (Adam-approved cadence; Phase 2 lockstep cutover 2026-11-28 — EC2 02:15 line is
# commented out, so this is now the ONLY evolve schedule. Never double-schedule.)
# - flock: never two runs at once
# - evolution runs at nice 10 / idle IO, memory-capped (RLIMIT_AS 450 MB), 40 min timeout
# - the Python runner honors --budget-min (stops mid-generation, writes best-so-far,
#   checkpoints the population so the next run continues). 30m budget leaves headroom
#   before the 40m hard timeout.
# - then `sync` paper-restarts the bot via botctl start-paper ONLY if the sealed
#   champion differs from what the bot runs (sync runs at normal priority, so the
#   restarted bot does not inherit nice/limits). Refuses if a live bot is running.
#   On Ubuntu botctl drives the krakenbot-paper.service systemd unit.
# - never loads .env; keys are not in this environment.
set -u
BOT=/root/cios/krakenbot
OUT=/root/cios/out
LOG="$OUT/evolve-cron.log"
mkdir -p "$OUT" /root/cios/evolve
exec 9>/root/cios/evolve/evolve.lock
flock -n 9 || { echo "$(date -u +%FT%TZ) skip: previous run still active" >>"$LOG"; exit 0; }
# Disk guard: skip if the root filesystem is over 85% full.
USE=$(df --output=pcent / | tail -1 | tr -dc 0-9)
if [ "${USE:-0}" -gt 85 ]; then echo "$(date -u +%FT%TZ) skip: disk ${USE}% full" >>"$LOG"; exit 0; fi
cd "$BOT" || exit 1
ENV=(env -i PATH=/usr/bin:/bin HOME=/root LANG=C.UTF-8 PYTHONUNBUFFERED=1 PYTHONPATH=. LIVE_TRADING=false EXECUTE_ORDERS=false KRAKEN_DIR=/root/cios/krakenbot)
echo "=== $(date -u +%FT%TZ) evolve run" >>"$LOG"
"${ENV[@]}" timeout 40m nice -n 10 ionice -c3 .venv/bin/python -m krakenbot.evolve run --budget-min 30 --lookback-days 14 --mem-mb 450 >>"$LOG" 2>&1
echo "run exit $?" >>"$LOG"
"${ENV[@]}" .venv/bin/python -m krakenbot.evolve sync >>"$LOG" 2>&1
# Keep the cron log small.
if [ "$(stat -c %s "$LOG")" -gt 2000000 ]; then tail -c 1000000 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"; fi
# Keep at most 200 run summaries.
ls -1t "$BOT/data/evolve/runs"/run-*.json 2>/dev/null | tail -n +201 | xargs -r rm -f

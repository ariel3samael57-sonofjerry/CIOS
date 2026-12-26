#!/bin/bash
# cios-detect timer watchdog: self-heal manual/accidental stops.
# Respects intentional rollback: if the timer is disabled/masked
# (detect-rollback.sh uses disable --now), stand down and log.
# Installed 2026-12-11 after two manual-stop deactivations (23:05/23:38 UTC)
# during parallel classifier sim work left the timer stopped.
set -u
LOG=/root/cios/state/detect-watchdog.jsonl
mkdir -p /root/cios/state
exec 9>/run/cios-detect-watchdog.lock
flock -n 9 || exit 0
ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
enabled=$(systemctl is-enabled cios-detect.timer 2>/dev/null || true); [ -n "$enabled" ] || enabled=unknown
active=$(systemctl is-active cios-detect.timer 2>/dev/null || true); [ -n "$active" ] || active=unknown
if [ "$enabled" != "enabled" ]; then
  echo "{\"ts\":\"$ts\",\"event\":\"timer_not_enabled\",\"enabled\":\"$enabled\",\"active\":\"$active\",\"action\":\"skip\"}" >> "$LOG"
  exit 0
fi
if [ "$active" = "active" ]; then
  exit 0
fi
echo "{\"ts\":\"$ts\",\"event\":\"timer_inactive\",\"enabled\":\"$enabled\",\"active\":\"$active\",\"action\":\"start\"}" >> "$LOG"
logger -t cios-detect-watchdog "cios-detect.timer was $active (enabled=$enabled); restarting"
systemctl start cios-detect.timer
sleep 2
after=$(systemctl is-active cios-detect.timer 2>/dev/null || true); [ -n "$after" ] || after=unknown
ts2=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "{\"ts\":\"$ts2\",\"event\":\"timer_restart_result\",\"after\":\"$after\"}" >> "$LOG"
logger -t cios-detect-watchdog "cios-detect.timer restart result: $after"
[ "$after" = "active" ]

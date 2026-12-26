#!/bin/bash
# Ubuntu health watchdog. Every 15 minutes. Supervisor of last resort.
# Watches the queue worker cadence, the Telegram agent, the Kraken paper
# bot (moved to Ubuntu 2026-11-27), disk, load, and reboot-needed.
# NEVER starts a second Telegram poller — only systemctl start cios-agent
# if the existing unit is dead. May restart the paper bot's EXISTING
# systemd unit (krakenbot-paper.service, Restart=always) if it is down —
# paper only, never live. Writes $STATE/health.json +
# $STATE/health-incidents.jsonl for the daily summary (EC2's sync-health
# no longer overwrites these since the bot moved here).
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/ubuntu-health-watchdog.lock"
exec 9>"$LOCK"
flock -n 9 || exit 0

LOG="$OUT/admin/ubuntu-health-watchdog.log"
HEALTH="$STATE/ubuntu-health.txt"
HEALTH_JSON="$STATE/health.json"
INCIDENTS_JSONL="$STATE/health-incidents.jsonl"
NOTIFY="$CIOS/bin/tg-notify"
mkdir -p "$(dirname "$LOG")" "$STATE"
log_w() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG"; }

incidents=()
INC_TMP="$(mktemp)"
trap 'rm -f "$INC_TMP"' EXIT
note() { incidents+=("$1"); printf '%s\n' "$1" >>"$INC_TMP"; log_w "INCIDENT $1"; }

# --- agent ---
if ! systemctl is-active --quiet cios-agent.service; then
  log_w "cios-agent is not active; starting the existing unit (not a second poller)"
  if systemctl start cios-agent.service >>"$LOG" 2>&1 && systemctl is-active --quiet cios-agent.service; then
    note "cios-agent was down; restarted the existing unit"
  else
    note "cios-agent restart failed"
  fi
fi

# --- paper bot (krakenbot-paper.service, PAPER ONLY) ---
BOT_ALIVE=0
BOT_PID=""
BOT_RESTARTED=0
if systemctl is-active --quiet krakenbot-paper.service; then
  BOT_ALIVE=1
  BOT_PID="$(systemctl show -p MainPID --value krakenbot-paper.service 2>/dev/null)"
else
  log_w "krakenbot-paper.service is not active; starting the existing unit"
  if systemctl start krakenbot-paper.service >>"$LOG" 2>&1 && systemctl is-active --quiet krakenbot-paper.service; then
    BOT_ALIVE=1
    BOT_PID="$(systemctl show -p MainPID --value krakenbot-paper.service 2>/dev/null)"
    BOT_RESTARTED=1
    note "paper bot was down; restarted the existing unit"
  else
    note "paper bot down and restart of the existing unit failed"
  fi
fi
# paper_state.json freshness (bot writes it on each tick; >15 min is wedged)
PS="/root/cios/krakenbot/data/paper_state.json"
PS_AGE=""
if [ -f "$PS" ]; then
  PS_AGE=$(( $(date +%s) - $(stat -c %Y "$PS") ))
  if [ "$PS_AGE" -gt 900 ]; then
    note "paper_state.json is $((PS_AGE/60)) min old (bot may be wedged)"
  fi
else
  note "paper_state.json missing at $PS"
fi

# --- queue cycle cadence (*/5). Alert only; do not start a cycle (reconciliation hold). ---
CYCLE_LOG="$OUT/cios-queue/cycle.log"
if [ -f "$CYCLE_LOG" ]; then
  age=$(( $(date +%s) - $(stat -c %Y "$CYCLE_LOG") ))
  # 20 minutes = 4 missed ticks at */5
  if [ "$age" -gt 1200 ]; then
    note "dev-cycle log is $((age/60)) min old (expected about every 5 min). Not starting a cycle."
  fi
  # Consecutive guard skips (2026-11-29 incident): the log stays fresh
  # while cycles skip, so the age check above does NOT catch a stall.
  # Count skips since the last completed cycle; 6 in a row = 30 min
  # of 5-min cycles with no completed run. Fires within ~15 min of
  # the 6th skip (watchdog runs every 15 min) via the ALERT path below.
  skip_n="$(tail -n 60 "$CYCLE_LOG" 2>/dev/null | awk '/cycle finished/ {n=0} /skip:/ {n++} END {print n+0}')"
  if [ "${skip_n:-0}" -ge 6 ]; then
    skip_last="$(grep 'skip:' "$CYCLE_LOG" 2>/dev/null | tail -1 | sed -E 's/^[^ ]+ [^ ]+ [^ ]+ //; s/ \[.*//' | cut -c1-160)"
    note "dev-cycle skipped on load guard ${skip_n} consecutive times (30+ min stalled; last: ${skip_last})"
  fi
  # Guard self-harm (2026-11-29 incident): an uncached du in the guard's
  # hot path made concurrent guard runs each spawn du and spike CPU.
  # With the 60s work-dir cache, at most one du should run at a time.
  du_n="$(pgrep -f 'du -sb /root/cios/queue/work' 2>/dev/null | wc -l)"
  if [ "${du_n:-0}" -ge 2 ]; then
    note "load guard is spawning ${du_n} concurrent du scans of the work dir (work-dir cache/lock not working)"
  fi
else
  note "dev-cycle log missing at $CYCLE_LOG"
fi

# --- disk / mem / load ---
dpct="$(disk_pct)"
if [ "${dpct:-0}" -gt 85 ]; then
  note "disk ${dpct}% used (limit 85%)"
fi
avail_kb="$(awk '/MemAvailable:/ {print $2}' /proc/meminfo)"
if [ -n "$avail_kb" ] && [ "$avail_kb" -lt 204800 ]; then
  note "MemAvailable $((avail_kb/1024)) MB is under 200 MB"
fi
load15="$(awk '{print $3}' /proc/loadavg)"
# 4 vCPU: alert if 15-min load stays above 6
awk -v l="$load15" 'BEGIN { exit !(l+0 >= 6.0) }' && note "15-min load $load15 is high on 4 vCPU"

# --- reboot flag (security-update or /var/run/reboot-required) ---
# After a reboot the kernel drops /var/run/reboot-required. A leftover
# state flag would keep alerting even though the reboot already applied.
if [ -f "$STATE/reboot-needed" ] && [ ! -f /var/run/reboot-required ]; then
  rm -f "$STATE/reboot-needed"
  log_w "cleared stale reboot-needed flag (reboot already applied; no /var/run/reboot-required)"
fi
REBOOT_NEEDED=0
REBOOT_REASON=""
if [ -f "$STATE/reboot-needed" ] || [ -f /var/run/reboot-required ]; then
  REBOOT_NEEDED=1
  if [ -f "$STATE/reboot-needed" ]; then
    REBOOT_REASON="$(tr '\n' ' ' < "$STATE/reboot-needed")"
  elif [ -f /var/run/reboot-required ]; then
    REBOOT_REASON="$(tr '\n' ' ' < /var/run/reboot-required)"
    if [ -f /var/run/reboot-required.pkgs ]; then
      REBOOT_REASON="${REBOOT_REASON} packages: $(tr '\n' ' ' < /var/run/reboot-required.pkgs)"
    fi
  fi
  note "reboot needed, not rebooting. ${REBOOT_REASON}"
fi

# --- scheduler job coverage (Phase 2, 2026-12-05): every schedule.ini job
# + cron-resident lanes + watched services. cios-job-watch sends its own
# deduped Telegram alerts; incidents also land in health.json via note().
if [ -x /root/cios/bin/cios-job-watch.py ]; then
  timeout 240 python3 /root/cios/bin/cios-job-watch.py >>"$LOG" 2>&1 || log_w "cios-job-watch failed rc=$?"
  if [ -f "$STATE/job-watch-incidents.txt" ]; then
    while IFS= read -r jw_line; do
      [ -n "$jw_line" ] && note "$jw_line"
    done < "$STATE/job-watch-incidents.txt"
  fi
fi

status="ok"
if [ "${#incidents[@]}" -gt 0 ]; then
  status="ALERT"
fi
{
  echo "$(date '+%Y-%m-%d %H:%M:%S %Z') $status host=$(hostname) disk=${dpct}% load=$(cat /proc/loadavg | awk '{print $1,$2,$3}') mem_avail_mb=$((avail_kb/1024)) agent=$(systemctl is-active cios-agent.service) bot=$(systemctl is-active krakenbot-paper.service) incidents=${#incidents[@]}"
  for i in "${incidents[@]:-}"; do
    [ -n "$i" ] && echo "  - $i"
  done
} >"$HEALTH"

# --- health.json + health-incidents.jsonl for the daily summary ---
# Same schema EC2's watchdog used, so daily-summary.sh reads it unchanged.
BOT_ALIVE="$BOT_ALIVE" BOT_PID="$BOT_PID" BOT_RESTARTED="$BOT_RESTARTED" \
  PS_AGE="$PS_AGE" REBOOT_NEEDED="$REBOOT_NEEDED" REBOOT_REASON="$REBOOT_REASON" \
  INC_TMP="$INC_TMP" HEALTH_JSON="$HEALTH_JSON" INCIDENTS_JSONL="$INCIDENTS_JSONL" \
  python3 - <<'PY'
import json, os, time
from datetime import datetime

def now_str():
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

# memory / swap / disk / load, read live from /proc
mi = {}
for line in open("/proc/meminfo"):
    k, v = line.split(":", 1)
    mi[k] = int(v.strip().split()[0])  # kB
ram_total = mi.get("MemTotal", 0) / 1024.0
ram_avail = mi.get("MemAvailable", 0) / 1024.0
ram_used_pct = (100.0 * (1 - ram_avail / ram_total)) if ram_total else 0
swap_total = mi.get("SwapTotal", 0) / 1024.0
swap_free = mi.get("SwapFree", 0) / 1024.0
swap_used = max(0.0, swap_total - swap_free)
try:
    swappiness = int(open("/proc/sys/vm/swappiness").read().strip())
except Exception:
    swappiness = None
load1, load5, load15 = [float(x) for x in open("/proc/loadavg").read().split()[:3]]
cpus = os.cpu_count() or 4
df = os.popen("df -P / | tail -1").read().split()
disk_used_pct = int(df[4].rstrip("%")) if len(df) >= 5 else 0
disk_avail_gb = int(df[3]) / 1024 / 1024 if len(df) >= 4 else 0

mem_pressure = (ram_avail < 200) or (swap_total > 0 and swap_used / swap_total >= 0.50) or (load1 >= cpus)
disk_flag = disk_used_pct >= 85
load_flag = load1 >= cpus + 0.5

incidents = []
inc_tmp = os.environ.get("INC_TMP", "")
if inc_tmp and os.path.exists(inc_tmp):
    with open(inc_tmp) as f:
        incidents = [ln.rstrip("\n") for ln in f if ln.strip()]

bot_alive = os.environ.get("BOT_ALIVE") == "1"
bot_pid = os.environ.get("BOT_PID") or None
try:
    bot_pid = int(bot_pid) if bot_pid else None
except ValueError:
    bot_pid = None
bot_restarted = os.environ.get("BOT_RESTARTED") == "1"
reboot_needed = os.environ.get("REBOOT_NEEDED") == "1"
reboot_reason = os.environ.get("REBOOT_REASON") or None

ok = bot_alive and not disk_flag and not mem_pressure and not incidents
payload = {
    "ts": time.time(),
    "when": now_str(),
    "ok": ok,
    "bot": {
        "alive": bot_alive,
        "pid": bot_pid,
        "cmd": "krakenbot.cli start-paper" if bot_alive else "",
        "mode": "paper" if bot_alive else "down",
        "paper_guard": True,
        "restarted": bot_restarted,
        "live_process": False,
    },
    "memory": {
        "ram_total_mb": round(ram_total, 1),
        "ram_available_mb": round(ram_avail, 1),
        "ram_used_pct": round(ram_used_pct, 1),
        "swap_total_mb": round(swap_total, 1),
        "swap_used_mb": round(swap_used, 1),
        "swappiness": swappiness,
        "pressure": mem_pressure,
    },
    "disk": {"used_pct": disk_used_pct, "avail_gb": round(disk_avail_gb, 2), "flagged": disk_flag},
    "load": {"avg1": load1, "avg5": load5, "avg15": load15, "cpus": cpus, "flagged": load_flag},
    "cron": {},
    "reboot_needed": reboot_needed,
    "reboot_reason": reboot_reason,
    "incidents": [{"when": now_str(), "kind": "watchdog", "detail": d} for d in incidents],
}
hj = os.environ["HEALTH_JSON"]
tmp = hj + ".tmp"
with open(tmp, "w") as f:
    f.write(json.dumps(payload, indent=1, sort_keys=True))
os.replace(tmp, hj)

ij = os.environ["INCIDENTS_JSONL"]
with open(ij, "a") as f:
    for d in incidents:
        f.write(json.dumps({"ts": time.time(), "when": now_str(), "kind": "watchdog", "detail": d}, sort_keys=True) + "\n")
PY

# Heartbeat for any future supervisor.
mkdir -p "$STATE/cron-heartbeat"
date '+%Y-%m-%d %H:%M:%S %Z' > "$STATE/cron-heartbeat/ubuntu-health-watchdog"

# job-watch lines alert through their own dedupe; keep them out of this msg
tg_incidents=()
for i in "${incidents[@]:-}"; do
  case "$i" in job-watch:*) ;; *) [ -n "$i" ] && tg_incidents+=("$i");; esac
done
if [ "$status" = "ALERT" ] && [ -x "$NOTIFY" ] && [ "${#tg_incidents[@]}" -gt 0 ]; then
  msg="Grok: Ubuntu health watchdog — ${tg_incidents[*]}"
  HOME=/root CIOS="$CIOS" TZ=America/New_York "$NOTIFY" --kind alert \
    --dedupe "ubuntu-watchdog-$(date '+%Y-%m-%d-%H')" \
    "$msg" >>"$LOG" 2>&1 || log_w "tg-notify failed"
fi
log_w "$status incidents=${#incidents[@]}"
exit 0

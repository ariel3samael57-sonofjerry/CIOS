#!/bin/bash
# CIOS health watchdog. Cron: every 15 minutes Eastern.
# Restarts the krakenbot PAPER process if it is dead. Never starts live mode.
# Also: cron heartbeats (~/cios/state/cron-heartbeat/), stale-lock cleaning,
# flag/catch-up of Grok jobs overdue by >2x cadence (short jobs only).
set -u
. /home/ec2-user/cios/bin/cios-admin.env
LOCK="$LOCKDIR/health-watchdog.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

BOTCTL="$BOT/bin/botctl"
JOURNAL="$BOT/data/journal.jsonl"
PIDFILE="$BOT/data/bot.pid"
HEALTH_JSON="$STATE/health.json"
HEALTH_TXT="$STATE/health.txt"
INCIDENTS="$STATE/health-incidents.jsonl"
REBOOT_FLAG="$STATE/reboot-needed"

export CIOS BOT STATE OUT JOURNAL PIDFILE BOTCTL HEALTH_JSON HEALTH_TXT INCIDENTS REBOOT_FLAG ADMIN_LOG

python3 - << 'PY'
from __future__ import annotations

import json, os, re, time, subprocess, traceback
from datetime import datetime, timezone, timedelta
from pathlib import Path

ET = timezone(timedelta(hours=-5))  # display fallback; prefer zone name via date
CIOS = Path(os.environ["CIOS"])
BOT = Path(os.environ["BOT"])
STATE = Path(os.environ["STATE"])
pidfile = Path(os.environ["PIDFILE"])
journal = Path(os.environ["JOURNAL"])
botctl = Path(os.environ["BOTCTL"])
health_json = Path(os.environ["HEALTH_JSON"])
health_txt = Path(os.environ["HEALTH_TXT"])
incidents_path = Path(os.environ["INCIDENTS"])
reboot_flag = Path(os.environ["REBOOT_FLAG"])
admin_log = Path(os.environ["ADMIN_LOG"])

def now_et():
    # Use system TZ which the wrapper set to America/New_York
    return datetime.now().astimezone()

def ts_iso(dt=None):
    d = dt or now_et()
    return d.strftime("%Y-%m-%d %H:%M:%S %Z")

def log(msg):
    admin_log.parent.mkdir(parents=True, exist_ok=True)
    with admin_log.open("a") as f:
        f.write("%s %s\n" % (ts_iso(), msg))

def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

incidents = []

def incident(kind, detail):
    rec = {"ts": time.time(), "when": ts_iso(), "kind": kind, "detail": detail}
    incidents.append(rec)
    with incidents_path.open("a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    log("INCIDENT %s: %s" % (kind, detail))

def cmdline(pid):
    try:
        return Path("/proc/%s/cmdline" % pid).read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
    except Exception:
        return ""

def pids_matching(substr):
    out = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        cmd = cmdline(p.name)
        if substr in cmd and "bin/bash" not in cmd and "flock" not in cmd:
            # skip the watchdog / ssh wrappers
            if "health-watchdog" in cmd or "cios-admin" in cmd:
                continue
            out.append((int(p.name), cmd))
    return out

# ---- bot ----
paper_procs = pids_matching("krakenbot.cli start-paper")
live_procs = pids_matching("krakenbot.cli start-live")
file_pid = None
if pidfile.exists():
    try:
        file_pid = int(pidfile.read_text().strip())
    except ValueError:
        file_pid = None

paper_alive = any(os.path.exists("/proc/%d" % pid) for pid, _ in paper_procs)
if file_pid and os.path.exists("/proc/%d" % file_pid) and "start-paper" in cmdline(file_pid):
    paper_alive = True
    pid = file_pid
    cmd = cmdline(file_pid)
elif paper_procs:
    pid = paper_procs[0][0]
    cmd = paper_procs[0][1]
else:
    pid = None
    cmd = ""

restarted = False
if live_procs and not paper_alive:
    incident("live_process_detected",
             "start-live is running (pids %s); not starting paper beside it" %
             ",".join(str(p) for p, _ in live_procs))
elif not paper_alive:
    log("paper bot dead; restarting with botctl start-paper")
    r = sh("cd %s && ./bin/botctl start-paper" % BOT)
    log("start-paper stdout: %s %s" % (r.stdout.strip(), r.stderr.strip()))
    time.sleep(2)
    restarted = True
    if pidfile.exists():
        try:
            pid = int(pidfile.read_text().strip())
        except ValueError:
            pid = None
    cmd = cmdline(pid) if pid else ""
    paper_alive = bool(pid and os.path.exists("/proc/%d" % pid) and "start-paper" in (cmd or ""))
    if paper_alive:
        incident("bot_restarted", "paper bot was dead; started pid %s" % pid)
    else:
        incident("bot_restart_failed", "start-paper did not leave a living start-paper process")

# PaperGuard: last START in the full journal (backward scan), else cmdline.
import importlib.machinery, importlib.util
_pg_path = CIOS / "bin" / "cios_paper_guard.py"
_pg_loader = importlib.machinery.SourceFileLoader("cios_paper_guard", str(_pg_path))
_pg_spec = importlib.util.spec_from_loader(_pg_loader.name, _pg_loader)
cios_paper_guard = importlib.util.module_from_spec(_pg_spec)
_pg_loader.exec_module(cios_paper_guard)

paper_guard = False
last_start = cios_paper_guard.find_last_start(journal)
proc_start = cios_paper_guard.process_start_ts(pid) if pid else None
paper_guard, pg_incident, last_start = cios_paper_guard.evaluate_paper_guard(
    last_start=last_start,
    paper_alive=paper_alive,
    cmd=cmd,
    live_procs=live_procs,
    process_start=proc_start,
)
if pg_incident:
    incident(pg_incident[0], pg_incident[1])

# ---- memory / swap / disk / load ----
def meminfo():
    d = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1)
        d[k] = int(v.strip().split()[0])  # kB
    return d

mi = meminfo()
ram_total = mi.get("MemTotal", 0) / 1024.0
ram_avail = mi.get("MemAvailable", 0) / 1024.0
ram_used_pct = (100.0 * (1 - ram_avail / ram_total)) if ram_total else 0
swap_total = mi.get("SwapTotal", 0) / 1024.0
swap_free = mi.get("SwapFree", 0) / 1024.0
swap_used = max(0.0, swap_total - swap_free)
try:
    swappiness = int(Path("/proc/sys/vm/swappiness").read_text().strip())
except Exception:
    swappiness = None

load1, load5, load15 = [float(x) for x in Path("/proc/loadavg").read_text().split()[:3]]
cpus = os.cpu_count() or 2

df = sh("df -P / | tail -1").stdout.split()
# filesystem, 1k-blocks, used, avail, use%, mount
disk_used_pct = int(df[4].rstrip("%")) if len(df) >= 5 else 0
disk_avail_gb = int(df[3]) / 1024 / 1024 if len(df) >= 4 else 0

mem_pressure = (ram_avail < 100) or (swap_total > 0 and swap_used / swap_total >= 0.50) or (load1 >= cpus)
disk_flag = disk_used_pct >= 80
load_flag = load1 >= cpus + 0.5
if disk_flag:
    incident("disk_high", "root disk %s%% used (threshold 80%%)" % disk_used_pct)
if mem_pressure:
    incident("memory_pressure",
             "avail=%.0fMB swap=%.0f/%.0fMB load1=%.2f" % (ram_avail, swap_used, swap_total, load1))

# ---- cron ages, heartbeats, stale locks, catch-up ----
import sys
sys.path.insert(0, str(CIOS / "bin"))
import cios_cron_watch
cron_result = cios_cron_watch.check(do_catchup=True)
cron = cron_result["cron"]
for ev in cron_result["incidents"]:
    incident(ev["kind"], ev["detail"])
# Muse-owned stale jobs are flagged here but never caught up or edited.

# reboot flag (set by security-update.sh); also live-check needs-restarting if present
reboot_needed = reboot_flag.exists()
reboot_reason = reboot_flag.read_text().strip() if reboot_needed else ""
try:
    r = subprocess.run(["needs-restarting", "-r"], capture_output=True, text=True)
    if r.returncode != 0:
        reboot_needed = True
        reboot_reason = (reboot_reason or r.stdout.strip() or r.stderr.strip() or "needs-restarting -r failed")
        if not reboot_flag.exists():
            reboot_flag.write_text(reboot_reason + "\n")
except FileNotFoundError:
    pass
if reboot_needed:
    # record once per day at most via incidents of this run
    incident("reboot_needed", reboot_reason or "kernel or core libs updated; no automatic reboot")


ROUTINE_KINDS = {"disk_high", "memory_pressure", "reboot_needed", "load_high"}
ALERT_STATE = CIOS / "state" / "health-alert-state.json"

def _alertable(incidents):
    # 2026-12-07 (Adam): cut routine security/health alert noise. Routine
    # steady-state conditions alert only on transition (new or worsened
    # severity bucket); genuine incidents always alert. Routine conditions
    # still appear in the hourly digest via incidents state.
    import json as _json
    try:
        prev = _json.loads(ALERT_STATE.read_text())
    except Exception:
        prev = {}
    cur = {}
    out = []
    for ev in incidents or []:
        kind = str(ev.get("kind") or "")
        detail = str(ev.get("detail") or "")
        if kind in ROUTINE_KINDS:
            bucket = detail.split("%")[0][-3:] if "%" in detail else detail[:40]
            cur[kind] = bucket
            if prev.get(kind) == bucket:
                continue  # steady state: digest only
        out.append(ev)
    for kind in ROUTINE_KINDS:
        if kind in prev and kind not in cur:
            out.append({"kind": kind + "_cleared", "detail": "condition cleared"})
    try:
        ALERT_STATE.write_text(_json.dumps(cur))
    except Exception:
        pass
    return out

def telegram_alert(incidents, restarted=False, paper_alive=True):
    """Best-effort alert on failures or overdue jobs. Deduped inside tg-notify."""
    helper = CIOS / "bin" / "tg-notify"
    if not os.access(helper, os.X_OK):
        return
    items = _alertable(list(incidents or []))
    if restarted and not paper_alive:
        items.append({"kind": "bot_restart_failed", "detail": "paper bot still down after restart"})
    elif restarted:
        items.append({"kind": "bot_restarted", "detail": "paper bot was down and was restarted"})
    if not items:
        return
    lines = ["CIOS health ALERT"]
    for ev in items[:12]:
        lines.append("- %s: %s" % (ev.get("kind"), ev.get("detail")))
    if len(items) > 12:
        lines.append("- ... %d more" % (len(items) - 12))
    key = ",".join(sorted({str(ev.get("kind") or "") for ev in items}))
    try:
        subprocess.run(
            [str(helper), "--kind", "alert", "--dedupe", key, "\n".join(lines)],
            timeout=30, capture_output=True, text=True,
        )
    except Exception:
        pass

ok = paper_alive and paper_guard and not disk_flag and not mem_pressure and not any(c["stale"] for c in cron.values()) and not live_procs
if restarted:
    ok = ok and paper_alive

payload = {
    "ts": time.time(),
    "when": ts_iso(),
    "ok": ok,
    "bot": {
        "alive": paper_alive,
        "pid": pid,
        "cmd": cmd,
        "mode": "paper" if (paper_alive and "start-paper" in (cmd or "")) else ("live" if live_procs else "down"),
        "paper_guard": paper_guard,
        "restarted": restarted,
        "live_process": bool(live_procs),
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
    "cron": cron,
    "reboot_needed": reboot_needed,
    "reboot_reason": reboot_reason or None,
    "incidents": incidents,
}

tmp = health_json.with_suffix(".tmp")
tmp.write_text(json.dumps(payload, indent=1, sort_keys=True))
os.replace(tmp, health_json)

status = "ok" if ok else "ALERT"
line = ("%s %s bot=%s/%s guard=%s disk=%s%% avail=%.1fG mem=%.0fMB_avail swap=%.0f/%.0fMB load=%.2f reboot=%s incidents=%d" %
        (ts_iso(), status,
         payload["bot"]["mode"], pid or "-",
         "yes" if paper_guard else "NO",
         disk_used_pct, disk_avail_gb, ram_avail, swap_used, swap_total, load1,
         "YES" if reboot_needed else "no",
         len(incidents)))
health_txt.write_text(line + "\n")
print(line)
try:
    telegram_alert(incidents, restarted=restarted, paper_alive=paper_alive)
except Exception:
    pass
PY

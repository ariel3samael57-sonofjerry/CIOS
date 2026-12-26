#!/usr/bin/env python3
"""CIOS permanent load guard (Adam approved 2026-12-22).

Protects phone WireGuard tunnel / DNS / SSH from CPU saturation.
Every 60s (timer): if load1 > 8 for 2 consecutive checks -> throttle
Mellum/stage6b, xAI burn, codeberg sync, kraken evolve/crash-slice
(runtime CPUQuota/CPUWeight + renice 15 + ionice idle).
If load1 < 5 for 5 consecutive checks -> restore normal quotas/nice.
Never touches WireGuard, dnsmasq, sshd, firewall, paper bots, lanes.
Runtime caps only: no unit files changed, reboot returns to normal and
guard re-throttles within ~3 min if load is still high.
"""
import json, os, re, subprocess, sys, time

STATE = "/root/cios/state/load-guard.json"
LOG = "/root/cios/state/load-guard.log"
HIGH, LOW, NEED, NEED_LOW = 8.0, 5.0, 2, 5
ENV = dict(os.environ, XDG_RUNTIME_DIR="/run/user/0")

# (manager, unit, throttle_quota, restore_quota or None=clear)
UNITS = [
    ("system", "cios-stage6b.service", "50%", "400%"),        # Mellum harvest
    ("system", "cios-codeberg-sync.service", "25%", None),      # codeberg mirror
    ("user", "cios-xai-burn.service", "300%", None),            # xAI burn = ALL lanes in one cgroup; 100% starved ~24 workers, load never fell (runnable throttled tasks), deadlock 2026-12-22
    ("user", "cios-kraken-evolve.service", "25%", None),        # kraken evolve
    ("user", "cios-kraken-stock-evolve.service", "25%", None),
    ("user", "cios-kraken-crash-slice.service", "25%", None),
    ("user", "cios-backup-prune.service", "25%", None),
    ("user", "cios-pr-pacer.service", "50%", None),
    ("system", "cios-otan-match.service", "50%", None),
]
# process patterns -> (throttle_nice, restore_nice)
PROCS = [
    (r"llama-server.*Mellum", 15, 0),
    (r"xai-burn-loop", 15, 0),
    (r"cios-codeberg-sync|git push codeberg", 15, 0),
    (r"krakenbot\.evolve|crash_slice|kraken.*evolve", 15, 10),
    (r"sealc\.py run|rclone copy|ubuntu-backup", 15, 0),
]

def log(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a") as f: f.write(line + "\n")
    except OSError: pass

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=20, env=ENV)

def set_unit(mgr, unit, quota, weight):
    args = ["systemctl"] + (["--user"] if mgr == "user" else []) + \
           ["set-property", "--runtime", unit, f"CPUWeight={weight}"]
    args.append(f"CPUQuota={quota}" if quota else "CPUQuota=")
    r = run(args)
    return r.returncode == 0

def llama_scope():
    """Transient scope unit running llama-server, if any."""
    try:
        pids = subprocess.check_output(["pgrep", "-f", "llama-server"], text=True).split()
    except subprocess.CalledProcessError:
        return None
    for pid in pids:
        try:
            cg = open(f"/proc/{pid}/cgroup").read()
        except OSError: continue
        m = re.search(r"/(run-[^/]+\.scope)", cg)
        if m: return m.group(1)
    return None

def renice_procs(throttle):
    n = 0
    out = subprocess.run(["ps", "-eo", "pid=,args="], capture_output=True, text=True).stdout
    for line in out.splitlines():
        line = line.strip()
        if not line: continue
        pid, _, args = line.partition(" ")
        if "cios-load-guard" in args: continue
        for pat, tn, rn in PROCS:
            if re.search(pat, args):
                nice = tn if throttle else rn
                try:
                    if os.getpriority(os.PRIO_PROCESS, int(pid)) != nice:
                        os.setpriority(os.PRIO_PROCESS, int(pid), nice); n += 1
                except (OSError, ValueError): pass
                if throttle:
                    run(["ionice", "-c", "3", "-p", pid])
                break
    return n

def apply(throttle):
    ok = []
    for mgr, unit, tq, rq in UNITS:
        if set_unit(mgr, unit, tq if throttle else rq, (100 if unit=="cios-xai-burn.service" else 10) if throttle else 100):
            ok.append(unit)
    scope = llama_scope()
    if scope:
        if set_unit("system", scope, "50%" if throttle else None, 10 if throttle else 100):
            ok.append(scope)
    n = renice_procs(throttle)
    log(f"{'THROTTLE' if throttle else 'RESTORE'} units={','.join(ok)} reniced={n}")

def main():
    force = sys.argv[1] if len(sys.argv) > 1 else None
    load1 = float(open("/proc/loadavg").read().split()[0])
    try: st = json.load(open(STATE))
    except Exception: st = {"throttled": False, "high": 0, "low": 0}
    if force == "throttle":
        apply(True); st.update(throttled=True, high=NEED, low=0)
    elif force == "restore":
        apply(False); st.update(throttled=False, high=0, low=NEED)
    elif force == "status":
        print(json.dumps({**st, "load1": load1})); return
    else:
        st["high"] = st.get("high", 0) + 1 if load1 > HIGH else 0
        st["low"] = st.get("low", 0) + 1 if load1 < LOW else 0
        if not st.get("throttled") and st["high"] >= NEED:
            log(f"load1={load1} >{HIGH} x{st['high']} sustained")
            apply(True); st["throttled"] = True
        elif st.get("throttled") and st["low"] >= NEED_LOW:
            log(f"load1={load1} <{LOW} x{st['low']} sustained")
            apply(False); st["throttled"] = False
        elif st.get("throttled"):
            apply(True)  # catch newly-started codeberg/kraken/llama procs
    st.update(load1=load1, updated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              thresholds={"high": HIGH, "low": LOW, "consecutive_checks": NEED, "restore_checks": NEED_LOW, "interval_sec": 60})
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as f: json.dump(st, f, indent=1)

if __name__ == "__main__":
    main()

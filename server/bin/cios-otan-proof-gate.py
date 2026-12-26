#!/usr/bin/env python3
"""OTAN live-proof gate: a repair closes only after live files change AND next hourly run passes.
Same-cause failures consolidate into one alert record. No firewall/guard changes."""
import hashlib, json, os, re, sqlite3, subprocess, time
from pathlib import Path

LIVE = ["/root/cios/security/siege-intel/nation/run_match.sh",
        "/root/cios/security/siege-intel/nation/nation_match.seal"]
BASELINE = {"run_match.sh": "bb88bd321558ae26e31dff1ce76a44720a35b6c042a9851b1e7e80c525051fd7",
            "nation_match.seal": "4b6067b1d7c69c95a6b682fef4c4517188d115002446a59e8fb6de9fc1470e79"}
STATE = Path("/root/cios/state/otan-proof-gate.json")
ALERT = Path("/root/cios/state/otan-consolidated-alert.json")
LOG = Path("/root/cios/state/nation-threat/match.log")

def sha(p):
    try: return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    except OSError: return None

def svc():
    out = subprocess.run(["systemctl","show","cios-otan-match","-p","Result","-p","ExecMainStatus","-p","ExecMainExitTimestamp","-p","ActiveState"],
                         capture_output=True, text=True).stdout
    return dict(l.split("=",1) for l in out.strip().splitlines() if "=" in l)

def cause():
    try: tail = LOG.read_text(errors="replace")[-8000:]
    except OSError: return "unknown"
    if "instruction limit" in tail: return "seal-instruction-limit-fixed-chunk-split"
    if "chunk" in tail.lower(): return "chunk-failure"
    return "exit-nonzero-unclassified"

now = int(time.time())
hashes = {Path(p).name: sha(p) for p in LIVE}
changed = any(hashes[k] != v for k, v in BASELINE.items())
s = svc()
hourly_ok = s.get("Result") == "success" and s.get("ExecMainStatus") == "0"

prev = {}
if STATE.exists():
    try: prev = json.loads(STATE.read_text())
    except Exception: prev = {}
# record when hashes first changed
changed_at = prev.get("hashes_changed_at")
if changed and prev.get("hashes") != hashes:
    changed_at = now
eligible = bool(changed and hourly_ok and changed_at)

db = sqlite3.connect("file:/root/cios/queue/queue.db?mode=ro", uri=True)
rows = db.execute("SELECT id,state,pr_number FROM jobs WHERE (title LIKE '%OTAN%' OR slug LIKE '%otan%') AND id>=17081 ORDER BY id").fetchall()
open_repairs = [r[0] for r in rows if r[1] not in ("done","failed")]
verdicts, reopened = {}, []
for jid, state, pr in rows:
    if state == "done":
        ok = eligible
        verdicts[str(jid)] = {"state": state, "pr": pr, "gate": "PASS" if ok else "FAIL-unproven",
                              "reason": None if ok else ("live files unchanged from Dec 23 baseline" if not changed else "next hourly run not passing")}
        # reopen only if no newer open repair already covers the same cause
        if not ok and not any(o > jid for o in open_repairs):
            r = subprocess.run(["/root/cios/bin/cq","retry",str(jid)], capture_output=True, text=True)
            reopened.append({"id": jid, "rc": r.returncode, "out": (r.stdout+r.stderr).strip()[:200]})
    else:
        verdicts[str(jid)] = {"state": state, "pr": pr, "gate": "open"}

alert = {}
if ALERT.exists():
    try: alert = json.loads(ALERT.read_text())
    except Exception: alert = {}
c = cause()
if not hourly_ok:
    if alert.get("cause") == c and alert.get("status") == "failing":
        alert.update(latest_failure=s.get("ExecMainExitTimestamp"), failures=alert.get("failures",1)+1,
                     repair_attempts=verdicts, new_cause=False)
    else:
        alert = {"status":"failing","cause":c,"first_failure":s.get("ExecMainExitTimestamp"),
                 "latest_failure":s.get("ExecMainExitTimestamp"),"failures":1,
                 "repair_attempts":verdicts,"new_cause":True,
                 "missing_proof":"changed live files + passing next hourly run"}
else:
    alert = {"status":"passing","cause":c,"latest_success":s.get("ExecMainExitTimestamp"),
             "repair_attempts":verdicts,"new_cause": alert.get("status")!="passing",
             "missing_proof": None if eligible else "changed live files"}
alert["updated_at"] = now
STATE.write_text(json.dumps({"checked_at":now,"hashes":hashes,"baseline":BASELINE,
    "hashes_changed":changed,"hashes_changed_at":changed_at,"hourly":s,"hourly_ok":hourly_ok,
    "eligible_to_close":eligible,"repairs":verdicts,"reopened":reopened}, indent=2))
ALERT.write_text(json.dumps(alert, indent=2))
print(json.dumps({"hashes_changed":changed,"hourly_ok":hourly_ok,"eligible":eligible,
                  "repairs":verdicts,"alert_status":alert["status"],"cause":c,"failures":alert.get("failures")}))

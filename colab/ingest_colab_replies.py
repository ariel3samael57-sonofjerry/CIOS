import subprocess
import os
import json
import hashlib
import time

def recount_backlog():
    base = "/root/cios/out/colab-coder-replies/"
    if not os.path.isdir(base):
        raise RuntimeError(f"backlog dir missing: {base}")
    files = [f for f in os.listdir(base) if f.endswith(".json")]
    seen = set()
    dupes = 0
    for f in files:
        with open(os.path.join(base, f), "r") as fh:
            data = json.load(fh)
        jid = data.get("job_id")
        chash = data.get("content_hash")
        key = (jid, chash)
        if key in seen:
            dupes += 1
        else:
            seen.add(key)
    return len(files), dupes

def reconcile_ledger():
    total, dupes = recount_backlog()
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    ledger_path = "/root/cios/out/progress_ledger.json"
    with open(ledger_path, "r") as fh:
        ledger = json.load(fh)
    ledger["last_recount"] = ts
    ledger["total_files"] = total
    ledger["duplicates"] = dupes
    with open(ledger_path, "w") as fh:
        json.dump(ledger, fh, indent=2)
    return ledger

def checkout_and_commit(job_id, branch, patch, expected_head):
    subprocess.check_call(["git", "checkout", branch])
    cur = subprocess.check_output(["git", "branch", "--show-current"]).decode().strip()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    if cur != branch or head != expected_head:
        raise RuntimeError(f"branch mismatch job {job_id}: {cur} != {branch}")
    subprocess.check_call(["git", "apply", patch])
    subprocess.check_call(["git", "commit", "-am", f"job {job_id}"])
def test_sequential_jobs():
    checkout_and_commit(3502, "3502", "vector_norm.patch", "628af56b")
    checkout_and_commit(2898, "2898", "vwap_deviation.patch", "30a4ba59")

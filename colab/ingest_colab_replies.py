import subprocess
import os
import json
import fcntl
import signal
from pathlib import Path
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

LOCK_PATH = "/root/cios/out/ingest.lock"
LEDGER_PATH = "/root/cios/out/progress_ledger.json"
BACKLOG_DIR = "/root/cios/out/colab-coder-replies/"
CHUNK_SIZE = 50
MAX_AGE_SEC = 300
WATCHDOG_THRESHOLD = 200


class IngestLock:
    def __init__(self, path=LOCK_PATH):
        self.path = path
        self.fd = None

    def acquire(self, owner, timeout=10):
        self.fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o644)
        start = time.time()
        while time.time() - start < timeout:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self._write_owner(owner)
                return True
            except BlockingIOError:
                if self._is_stale():
                    self._break_stale()
                    continue
                time.sleep(0.1)
        return False

    def _write_owner(self, owner):
        os.ftruncate(self.fd, 0)
        os.write(self.fd, json.dumps({"owner": owner, "pid": os.getpid(), "ts": time.time()}).encode())
        os.fsync(self.fd)

    def _read_owner(self):
        os.lseek(self.fd, 0, os.SEEK_SET)
        data = os.read(self.fd, 4096)
        if not data:
            return None
        try:
            return json.loads(data.decode())
        except json.JSONDecodeError:
            return None

    def _is_stale(self):
        info = self._read_owner()
        if not info:
            return True
        age = time.time() - info.get("ts", 0)
        pid = info.get("pid")
        if age > MAX_AGE_SEC:
            if pid and self._pid_alive(pid):
                return False
            return True
        return False

    def _pid_alive(self, pid):
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False

    def _break_stale(self):
        os.lseek(self.fd, 0, os.SEEK_SET)
        os.ftruncate(self.fd, 0)
        os.write(self.fd, b"")
        os.fsync(self.fd)

    def release(self):
        if self.fd is not None:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
            os.close(self.fd)
            self.fd = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
        return False


def load_ledger():
    if os.path.exists(LEDGER_PATH):
        with open(LEDGER_PATH, "r") as fh:
            return json.load(fh)
    return {"processed": {}, "last_offset": 0, "last_recount": None}


def save_ledger(ledger):
    with open(LEDGER_PATH, "w") as fh:
        json.dump(ledger, fh, indent=2)


def watchdog_check(ledger):
    total, dupes = recount_backlog()
    if total > WATCHDOG_THRESHOLD:
        alert = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "level": "WARN",
            "metric": "backlog_growth",
            "total_files": total,
            "threshold": WATCHDOG_THRESHOLD,
            "duplicates": dupes,
        }
        alert_path = "/root/cios/out/watchdog_alerts.json"
        alerts = []
        if os.path.exists(alert_path):
            with open(alert_path, "r") as fh:
                alerts = json.load(fh)
        alerts.append(alert)
        with open(alert_path, "w") as fh:
            json.dump(alerts[-100:], fh, indent=2)
    return total, dupes


def ingest_chunk(owner, chunk_size=CHUNK_SIZE):
    lock = IngestLock()
    if not lock.acquire(owner):
        raise RuntimeError(f"could not acquire lock for {owner}")

    try:
        ledger = load_ledger()
        files = sorted([f for f in os.listdir(BACKLOG_DIR) if f.endswith(".json")])
        offset = ledger.get("last_offset", 0)
        processed = ledger.get("processed", {})

        count = 0
        for f in files[offset:offset + chunk_size]:
            fpath = os.path.join(BACKLOG_DIR, f)
            with open(fpath, "r") as fh:
                data = json.load(fh)
            jid = data.get("job_id")
            chash = data.get("content_hash")
            key = f"{jid}:{chash}"
            if key in processed:
                continue
            processed[key] = {"ts": time.time(), "file": f}
            count += 1

        ledger["processed"] = processed
        ledger["last_offset"] = offset + chunk_size
        ledger["last_ingest"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_ledger(ledger)

        watchdog_check(ledger)
        return count
    finally:
        lock.release()


def resume_ingest(owner, max_chunks=10, deadline_sec=60):
    start = time.time()
    total_processed = 0
    for _ in range(max_chunks):
        if time.time() - start > deadline_sec:
            break
        n = ingest_chunk(owner)
        total_processed += n
        if n == 0:
            break
    return total_processed


def checkout_and_commit(job_id, branch, patch, expected_head):
    subprocess.check_call(["git", "checkout", branch])
    cur = subprocess.check_output(["git", "branch", "--show-current"]).decode().strip()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    if cur != branch or head != expected_head:
        raise RuntimeError(f"branch mismatch job {job_id}: {cur} != {branch}")
    subprocess.check_call(["git", "apply", patch])
    subprocess.check_call(["git", "commit", "-am", f"job {job_id}"])
def test_lock_stale_vs_live():
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        lock_path = tf.name
    try:
        lock1 = IngestLock(lock_path)
        assert lock1.acquire("owner1")
        lock1.release()

        lock2 = IngestLock(lock_path)
        assert lock2.acquire("owner2")
        info = lock2._read_owner()
        assert info["owner"] == "owner2"
        lock2.release()

        lock3 = IngestLock(lock_path)
        lock3.fd = os.open(lock_path, os.O_RDWR)
        os.write(lock3.fd, json.dumps({"owner": "dead", "pid": 999999, "ts": time.time() - 400}).encode())
        os.fsync(lock3.fd)
        assert lock3._is_stale()
        lock3.release()
    finally:
        os.unlink(lock_path)


def test_sequential_jobs():
    checkout_and_commit(3502, "3502", "vector_norm.patch", "628af56b")
    checkout_and_commit(2898, "2898", "vwap_deviation.patch", "30a4ba59")
    test_lock_stale_vs_live()
    print("lock stale vs live test passed")

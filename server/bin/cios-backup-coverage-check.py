#!/usr/bin/env python3
"""Backup coverage check for Dec 28 restore-test gaps.
Manifest (names+hashes) stays server-side; outputs counts/reasons only.
No secret contents are read into any report; hashing only.
"""
import argparse, hashlib, json, os, re, sqlite3, subprocess, sys, tarfile
from datetime import datetime, timezone

GAPS = "/root/cios/state/restore-gaps-20261230"
MANIFEST = os.path.join(GAPS, "coverage-manifest.json")
HISTORY = os.path.join(GAPS, "coverage-history.jsonl")
LATEST = os.path.join(GAPS, "coverage-latest.json")
CHANGED = "/root/cios/state/daily-backup/secrets-manifest.json.changed"
BASELINE = "/root/cios/state/daily-backup/secrets-manifest.json"
STATE = "/root/cios/state/daily-backup.json"

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def init_manifest():
    changed = json.load(open(CHANGED))["changed"]
    baseline = json.load(open(BASELINE))
    entries = []
    for name in changed:
        entries.append({
            "name": name,
            "baseline_sha256": baseline["hashes"].get(name),
            "current_sha256": sha256(name) if os.path.exists(name) else None,
            "exists": os.path.exists(name),
        })
    m = {"created_utc": now(), "baseline_utc": baseline.get("baseline_utc"),
         "count": len(entries), "entries": entries}
    os.makedirs(GAPS, exist_ok=True)
    with open(MANIFEST, "w") as f:
        json.dump(m, f, indent=2)
    os.chmod(MANIFEST, 0o600)
    return m

def latest_set():
    sets = []
    for d in os.listdir("/root"):
        mm = re.fullmatch(r"server-backup-(\d{8})", d)
        if mm:
            sets.append((mm.group(1), os.path.join("/root", d)))
    return sorted(sets)[-1] if sets else (None, None)

def detect_check(set_dir, detect_path=None):
    tmp = None
    path = detect_path
    if path is None:
        main = [f for f in os.listdir(set_dir) if f.endswith(".tar.gz") and "secrets" not in f]
        if not main:
            return "no-main-tarball"
        tmp = os.path.join(GAPS, "detect-extract-tmp.db")
        try:
            with tarfile.open(os.path.join(set_dir, sorted(main)[-1]), "r:gz") as tf:
                member = tf.extractfile("./root/cios/state/detect.db")
                if member is None:
                    return "detect.db-not-in-backup"
                with open(tmp, "wb") as out:
                    out.write(member.read())
            path = tmp
        except Exception as e:
            return f"extract-failed:{type(e).__name__}"
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True)
        rows = [r[0] for r in con.execute("PRAGMA integrity_check")]
        con.close()
        result = "ok" if rows == ["ok"] else "index-corrupt"
    except Exception as e:
        result = f"check-failed:{type(e).__name__}"
    if tmp and os.path.exists(tmp):
        os.remove(tmp)
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--proof", action="store_true")
    ap.add_argument("--detect-path")
    args = ap.parse_args()
    m = init_manifest() if args.init or not os.path.exists(MANIFEST) else json.load(open(MANIFEST))
    set_date, set_dir = latest_set()
    archive_date = None
    if set_dir:
        for f in os.listdir(set_dir):
            mm = re.search(r"secrets-(\d{8})\.tar\.gz\.gpg$", f)
            if mm:
                archive_date = mm.group(1)
    try:
        state = json.load(open(STATE))
    except Exception:
        state = {}
    current_changed = set()
    try:
        current_changed = set(json.load(open(CHANGED))["changed"])
    except Exception:
        pass
    manifest_date = m["created_utc"][:10].replace("-", "")
    covered, reasons = 0, {}
    for e in m["entries"]:
        cur = sha256(e["name"]) if os.path.exists(e["name"]) else None
        if cur is None:
            reasons["file-missing"] = reasons.get("file-missing", 0) + 1
        elif cur == e["baseline_sha256"]:
            covered += 1
        elif archive_date and archive_date > manifest_date and e["name"] not in current_changed:
            covered += 1
        else:
            r = "secrets-archive-predates-change-rebuild-needs-on-host-passphrase"
            reasons[r] = reasons.get(r, 0) + 1
    detect = detect_check(set_dir, args.detect_path) if set_dir else "no-backup-set"
    uncovered = m["count"] - covered
    closed = uncovered == 0 and detect == "ok"
    # repeat history: scheduled (non-proof) runs with uncovered>0
    repeats = 0
    if os.path.exists(HISTORY):
        for line in open(HISTORY):
            try:
                h = json.loads(line)
                if not h.get("proof") and h.get("uncovered", 0) > 0:
                    repeats += 1
            except Exception:
                pass
    if not args.proof and uncovered > 0:
        repeats += 1
    rec = {"utc": now(), "proof": bool(args.proof), "set_date": set_date,
           "secrets_archive_date": archive_date,
           "secrets_changed_flag": state.get("secrets_changed"),
           "manifest_count": m["count"], "covered": covered,
           "uncovered": uncovered, "reasons": reasons,
           "detect_integrity": detect, "scheduled_repeat_count": repeats,
           "closed": closed}
    with open(HISTORY, "a") as f:
        f.write(json.dumps(rec) + "\n")
    with open(LATEST, "w") as f:
        json.dump(rec, f, indent=2)
    if closed and not args.proof:
        subprocess.run(["systemctl", "--user", "disable", "--now",
                        "cios-backup-coverage-check.timer"],
                       capture_output=True)
    print(json.dumps(rec, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())

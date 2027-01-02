#!/usr/bin/env python3
"""
Live-to-repo allowlisted sync with secret-scan gate and drift metric.
One-way sync: live -> server/ tree. Denylist *.env by pattern.
Hash manifest + daily drift count to decision ledger.
First commit flagged for human secret review.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

LIVE_ROOT = Path("/live")
REPO_ROOT = Path("/repo")
SERVER_DIR = REPO_ROOT / "server"
ALLOWLIST = [
    "queue/**",
    "bin/**",
    "security/**",
    "botlib/**",
    "scheduler/**",
    "systemd/**",
]
DENYLIST_PATTERNS = ["**/*.env", "**/*.key", "**/*.pem", "**/secrets/**"]
MANIFEST_PATH = SERVER_DIR / ".sync_manifest.json"
LEDGER_PATH = REPO_ROOT / "decision_ledger.jsonl"
FIRST_COMMIT_FLAG = REPO_ROOT / ".first_sync_needs_review"


def match_pattern(path: Path, patterns: list[str]) -> bool:
    import fnmatch
    rel = str(path)
    for pat in patterns:
        if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(path.name, pat):
            return True
    return False


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_secrets(path: Path) -> list[str]:
    findings = []
    try:
        content = path.read_text(errors="ignore")
    except Exception:
        return findings
    for i, line in enumerate(content.splitlines(), 1):
        if any(kw in line.lower() for kw in ("api_key", "secret", "password", "token", "private_key")):
            if "=" in line and not line.strip().startswith("#"):
                findings.append(f"{path}:{i}: potential secret")
    return findings


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text())
    return {}


def save_manifest(manifest: dict):
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))


def append_ledger(entry: dict):
    entry["timestamp"] = datetime.now(timezone.utc).isoformat()
    with LEDGER_PATH.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def main() -> int:
    if not LIVE_ROOT.exists():
        print(f"Live root {LIVE_ROOT} does not exist", file=sys.stderr)
        return 1

    SERVER_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    new_manifest = {}
    drift_count = 0
    secret_findings = []
    first_sync = not MANIFEST_PATH.exists()

    for live_file in LIVE_ROOT.rglob("*"):
        if not live_file.is_file():
            continue
        rel = live_file.relative_to(LIVE_ROOT)
        rel_str = str(rel)

        allowed = any(fnmatch.fnmatch(rel_str, pat) for pat in ALLOWLIST)
        if not allowed:
            continue
        if match_pattern(rel, DENYLIST_PATTERNS):
            continue

        h = file_hash(live_file)
        new_manifest[rel_str] = h

        if rel_str not in manifest or manifest[rel_str] != h:
            drift_count += 1
            dest = SERVER_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(live_file.read_bytes())

        secret_findings.extend(scan_secrets(live_file))

    for rel_str in list(manifest.keys()):
        if rel_str not in new_manifest:
            drift_count += 1
            (SERVER_DIR / rel_str).unlink(missing_ok=True)

    save_manifest(new_manifest)

    append_ledger({
        "event": "live_sync",
        "drift_count": drift_count,
        "files_synced": len(new_manifest),
        "secret_findings": len(secret_findings),
    })

    if secret_findings:
        print("SECRET SCAN FINDINGS:", file=sys.stderr)
        for f in secret_findings:
            print(f"  {f}", file=sys.stderr)
        if first_sync:
            FIRST_COMMIT_FLAG.write_text("First sync contains secret findings; human review required\n")
            print("First commit flagged for human secret review", file=sys.stderr)
        return 2

    if first_sync:
        FIRST_COMMIT_FLAG.write_text("First sync complete; human review recommended\n")
        print("First commit flagged for human review", file=sys.stderr)

    print(f"Sync complete: {len(new_manifest)} files, {drift_count} drifts")
    return 0


if __name__ == "__main__":
    import fnmatch
    sys.exit(main())

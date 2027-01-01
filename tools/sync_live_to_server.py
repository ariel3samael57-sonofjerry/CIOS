#!/usr/bin/env python3
"""AUDIT26-3: Live-to-repo allowlisted sync job with secret-scan gate and drift metric."""

import hashlib
import os
import re
import sys

ALLOWLIST = (
    "queue/",
    "bin/",
    "security/",
    "botlib/",
    "scheduler/",
    "systemd/",
    "worker.py",
)

DENY_PATTERNS = (
    re.compile(r"(^|/)\.env($|\..*)"),
    re.compile(r".*\.key$"),
    re.compile(r".*\.pem$"),
    re.compile(r".*secret.*", re.IGNORECASE),
)

SECRET_CONTENT_PATTERNS = (
    re.compile(r"-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----"),
    re.compile(r"(api[_-]?key|secret|password|token)\s*=\s*['\"][A-Za-z0-9_/-]{8,}['\"]", re.IGNORECASE),
)


def is_allowlisted(rel_path: str) -> bool:
    for prefix in ALLOWLIST:
        if prefix.endswith("/"):
            if rel_path.startswith(prefix):
                return True
        elif rel_path == prefix:
            return True
    return False


def is_denylisted(rel_path: str) -> bool:
    return any(p.search(rel_path) for p in DENY_PATTERNS)


def scan_for_secrets(data: bytes, path: str) -> bool:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    for pattern in SECRET_CONTENT_PATTERNS:
        if pattern.search(text):
            return True
    return False


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sync_live(live_dir: str, server_tree_dir: str, ledger_file: str) -> int:
    if not os.path.exists(live_dir):
        sys.stderr.write(f"Live dir missing: {live_dir}\n")
        return 1

    os.makedirs(server_tree_dir, exist_ok=True)
    drift_count = 0
    manifest_entries = []

    for root, _, files in os.walk(live_dir):
        for fname in sorted(files):
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, live_dir).replace("\\", "/")

            if not is_allowlisted(rel_path):
                continue
            if is_denylisted(rel_path):
                continue

            with open(full_path, "rb") as f:
                content = f.read()

            if scan_for_secrets(content, rel_path):
                sys.stderr.write(f"FATAL: Secret detected in {rel_path}\n")
                return 2

            digest = compute_sha256(content)
            dest_path = os.path.join(server_tree_dir, rel_path)

            existing_digest = None
            if os.path.exists(dest_path):
                with open(dest_path, "rb") as ef:
                    existing_digest = compute_sha256(ef.read())

            if existing_digest != digest:
                drift_count += 1
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                with open(dest_path, "wb") as out_f:
                    out_f.write(content)

            manifest_entries.append(f"{digest}  {rel_path}\n")

    manifest_path = os.path.join(server_tree_dir, "MANIFEST.sha256")
    with open(manifest_path, "w", encoding="utf-8") as mf:
        mf.writelines(manifest_entries)

    os.makedirs(os.path.dirname(ledger_file), exist_ok=True)
    with open(ledger_file, "a", encoding="utf-8") as lf:
        lf.write(f"drift_count={drift_count} items={len(manifest_entries)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(sync_live("live", "server", "decision_ledger.txt"))

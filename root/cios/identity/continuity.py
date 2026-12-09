#!/usr/bin/env python3
"""PER-3 identity continuity (snapshot/restore + handoff)."""
import hashlib
import json
import os
import sys

MANIFEST = "manifest.sha256"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(identity_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name in ("identity.json", "biography.txt", "self-model.txt", "commitments.txt"):
        src = os.path.join(identity_dir, name)
        if os.path.exists(src):
            with open(src) as f:
                data = f.read()
            with open(os.path.join(out_dir, name), "w") as f:
                f.write(data)
    m = _sha256(os.path.join(out_dir, "identity.json"))
    with open(os.path.join(out_dir, MANIFEST), "w") as f:
        f.write(m)


def restore(in_dir, target_dir):
    mfile = os.path.join(in_dir, MANIFEST)
    if not os.path.exists(mfile):
        print("no manifest", file=sys.stderr)
        return False
    expected = open(mfile).read().strip()
    actual = _sha256(os.path.join(in_dir, "identity.json"))
    if expected != actual:
        print("hash mismatch", file=sys.stderr)
        return False
    os.makedirs(target_dir, exist_ok=True)
    for name in ("identity.json", "biography.txt", "self-model.txt", "commitments.txt"):
        src = os.path.join(in_dir, name)
        if os.path.exists(src):
            with open(src) as f:
                data = f.read()
            with open(os.path.join(target_dir, name), "w") as f:
                f.write(data)
    return True

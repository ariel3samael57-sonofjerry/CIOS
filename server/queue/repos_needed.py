#!/usr/bin/env python3
"""Flag GitHub repos Ariel must create. The token cannot POST /user/repos (403)."""
from __future__ import annotations
import re, time
from pathlib import Path

os_tz_set = True
import os
os.environ.setdefault("TZ", "America/New_York")
if hasattr(time, "tzset"):
    time.tzset()

PATH = Path.home() / "cios" / "out" / "repos_needed.md"
HEADER = """# Repos Ariel needs to create

The GitHub token cannot `POST /user/repos` (403). Please create each repo under
`ariel3samael57-sonofjerry`, then tell CENTCOMM so we can push and open PRs.

| Date (ET) | Name | Purpose | Status |
|-----------|------|---------|--------|
"""


def flag_repo_needed(name: str, purpose: str) -> bool:
    """Append a pending row if this name is not already listed as pending. Returns True if new."""
    name = (name or "").strip().strip("/")
    name = re.sub(r"[^A-Za-z0-9._-]", "-", name)
    if not name:
        return False
    purpose = re.sub(r"\s+", " ", (purpose or "").strip())[:200]
    PATH.parent.mkdir(parents=True, exist_ok=True)
    if not PATH.exists():
        PATH.write_text(HEADER)
    body = PATH.read_text()
    # already pending?
    for line in body.splitlines():
        if re.search(r"\|\s*" + re.escape(name) + r"\s*\|", line, re.I):
            if re.search(r"pending", line, re.I):
                return False
    date = time.strftime("%Y-%m-%d %I:%M %p %Z")
    with PATH.open("a") as f:
        f.write(f"| {date} | {name} | {purpose} | pending |\n")
    return True


def pending() -> list:
    if not PATH.exists():
        return []
    rows = []
    for line in PATH.read_text().splitlines():
        if line.startswith("|") and "pending" in line.lower() and "Status" not in line and "----" not in line:
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 3:
                rows.append({"date": cols[0], "name": cols[1], "purpose": cols[2], "status": cols[3] if len(cols) > 3 else "pending"})
    return rows

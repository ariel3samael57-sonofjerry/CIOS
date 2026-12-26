"""Shared "recent changes" helper for the hourly digest and the daily summary.

Returns up to 4 notable changes from the last 24 h, newest first:
  1. Last Colab batch landing, parsed from COLAB-ROTATION.md
     (updated by the ingest hook; only if completed within 24 h).
  2. Collab board announcements: /root/cios/collab/*.md modified in the
     last 24 h (skips report/standing files, not announcements).
  3. Latest commit on ec2/local-main-dec1 (local only, Dec 1 hold).

recent_changes() returns a list of plain strings (no bullet character);
callers format them (digest uses "• ", summary uses "- ").
Never raises: any failure yields fewer items, or [].
"""
from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
CIOS = Path("/root/cios")
COLLAB_DIR = CIOS / "collab"
GIT_WORKTREE = CIOS / "queue" / "work" / "CIOS"
CHANGES_WINDOW_H = 24
CHANGES_MAX = 4
# Board files that are reports/standing docs, not change announcements.
CHANGES_SKIP_PREFIXES = ("daily-summary-", "grok-auto-report-")
CHANGES_SKIP_NAMES = {"POLICY.md", "HANDOFF-FOR-MUSE.md"}


def _board_title(path: Path) -> str:
    # One-line title for a collab board post: first '# ...' heading,
    # else the Subject: line, else the first real line.
    try:
        text = path.read_text(errors="replace")
    except Exception:
        return ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("# "):
            title = line[2:].strip()
            title = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}[^)]*\)\s*$", "", title)
            return title
        if line.lower().startswith("subject:"):
            return line.split(":", 1)[1].strip()
    for raw in text.splitlines():
        line = raw.strip()
        if line and not line.lower().startswith(("to:", "from:", "date:")):
            return line
    return ""


def recent_changes(max_items: int = CHANGES_MAX,
                   window_h: int = CHANGES_WINDOW_H) -> list[str]:
    """Recent notable changes, newest first. Never raises."""
    items: list[tuple[float, str]] = []
    try:
        now = datetime.now(ET)
        cutoff = now.timestamp() - window_h * 3600
        # 1. Last Colab batch landing (rotation file, updated by ingest hook).
        try:
            rot = (CIOS / "colab" / "COLAB-ROTATION.md").read_text(errors="replace")
            m = re.search(r"Last completed:\s*(b\d+).*?\((\d+)/(\d+) landed ready-for-pr", rot)
            tm = re.search(r"completed ~?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", rot)
            if m and tm:
                dt = datetime.strptime(tm.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=ET)
                if dt.timestamp() >= cutoff:
                    items.append((dt.timestamp(),
                                  f"{m.group(1)} landed {m.group(2)}/{m.group(3)} ready-for-pr (Colab)"))
        except Exception:
            pass
        # 2. Collab board announcements (newest first by mtime).
        try:
            if COLLAB_DIR.is_dir():
                for path in sorted(COLLAB_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
                    if path.stat().st_mtime < cutoff:
                        continue
                    if path.name.startswith(CHANGES_SKIP_PREFIXES) or path.name in CHANGES_SKIP_NAMES:
                        continue
                    title = _board_title(path)
                    if title:
                        items.append((path.stat().st_mtime, title[:110]))
        except Exception:
            pass
        # 3. Latest commit on ec2/local-main-dec1 (local only, Dec 1 hold).
        try:
            proc = subprocess.run(
                ["git", "-C", str(GIT_WORKTREE), "log", "ec2/local-main-dec1", "-1",
                 "--format=%ct %h %s"],
                capture_output=True, text=True, timeout=15)
            parts = (proc.stdout or "").strip().split(" ", 2)
            if len(parts) == 3 and parts[0].isdigit() and int(parts[0]) >= cutoff:
                items.append((float(parts[0]), f"{parts[1]} {parts[2][:100]}"))
        except Exception:
            pass
    except Exception:
        return []
    items.sort(key=lambda t: t[0], reverse=True)
    seen: set[str] = set()
    out: list[str] = []
    for _ts, text in items:
        key = text.lower()[:60]
        if key in seen:
            continue
        seen.add(key)
        out.append(text)
        if len(out) >= max_items:
            break
    return out

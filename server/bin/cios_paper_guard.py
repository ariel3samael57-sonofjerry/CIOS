#!/usr/bin/env python3
"""Paper-mode detection for the CIOS health watchdog.

The previous guard only read the last 256 KiB of journal.jsonl for a
START event. A long-running paper process writes that START once at
boot, so it rotates out of a short tail and the guard falsely reports
paper_guard_unknown.

This module:
  * scans the journal backward from the end of the file (the whole
    file, in chunks) and, if needed, uncompressed rotated
    journal-*.jsonl siblings in the same directory
  * ignores a START that is older than the current process (with a
    small grace for clock/tick rounding)
  * falls back to the process command line (start-paper vs start-live)

It does not read .env, keys, or wallets, and it does not start, stop,
or change trading.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

START_GRACE_S = 60
CHUNK_SIZE = 262144


def process_start_ts(pid):
    """Unix time when *pid* started, or None if it cannot be read."""
    if not pid:
        return None
    try:
        stat = Path("/proc/%s/stat" % pid).read_text()
        rparen = stat.rfind(")")
        fields = stat[rparen + 1:].split()
        starttime_ticks = int(fields[19])
        uptime = float(Path("/proc/uptime").read_text().split()[0])
        hz = os.sysconf("SC_CLK_TCK") or 100
        return time.time() - (uptime - starttime_ticks / float(hz))
    except Exception:
        return None


def _parse_start(line: bytes):
    try:
        ev = json.loads(line.decode("utf-8", "replace"))
    except Exception:
        return None
    if isinstance(ev, dict) and ev.get("event") == "START":
        return ev
    return None


def find_last_start_in_file(path, chunk_size=CHUNK_SIZE):
    """Return the last START event in *path*, or None.

    Reads backward in chunks so a START near the beginning of a large
    journal is still found, without requiring the whole file in memory.
    """
    path = Path(path)
    try:
        size = path.stat().st_size
    except OSError:
        return None
    if size <= 0:
        return None
    with path.open("rb") as f:
        pos = size
        buf = b""
        while pos > 0 or buf:
            if pos > 0:
                read = min(chunk_size, pos)
                pos -= read
                f.seek(pos)
                buf = f.read(read) + buf
            if pos > 0:
                nl = buf.find(b"\n")
                if nl == -1:
                    continue
                chunk, buf = buf[nl + 1:], buf[:nl]
            else:
                chunk, buf = buf, b""
            for line in reversed(chunk.splitlines()):
                ev = _parse_start(line)
                if ev is not None:
                    return ev
    return None


def _rotated_journals(journal: Path):
    parent = journal.parent
    out = []
    for p in parent.glob("journal-*.jsonl"):
        if p.is_file() and p != journal:
            out.append(p)
    # Newest rotated file first (closest to the live file).
    out.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return out


def find_last_start(journal, chunk_size=CHUNK_SIZE):
    """Last START in the live journal, else in rotated uncompressed siblings."""
    journal = Path(journal)
    ev = find_last_start_in_file(journal, chunk_size=chunk_size)
    if ev is not None:
        return ev
    for sibling in _rotated_journals(journal):
        ev = find_last_start_in_file(sibling, chunk_size=chunk_size)
        if ev is not None:
            return ev
    return None


def _start_belongs_to_process(last_start, process_start, grace=START_GRACE_S):
    if not last_start or process_start is None:
        return last_start is not None
    ts = last_start.get("ts")
    try:
        ts = float(ts)
    except (TypeError, ValueError):
        return True
    return ts >= (process_start - grace)


def _cmd_is_live(cmd, live_procs):
    cmd = cmd or ""
    return ("start-live" in cmd) or bool(live_procs)


def _cmd_is_paper(cmd):
    cmd = cmd or ""
    return ("start-paper" in cmd) and ("start-live" not in cmd)


def start_is_paper(last_start):
    """True iff a START event is unambiguously paper (same rules as before)."""
    live_flag = bool(last_start.get("live"))
    exec_flag = bool(last_start.get("execute_orders"))
    mode = last_start.get("mode")
    return (live_flag is False) and (exec_flag is False) and (mode == "paper" or mode is None)


def evaluate_paper_guard(last_start, paper_alive, cmd, live_procs=None,
                         process_start=None, start_grace=START_GRACE_S):
    """Decide whether the paper guard is satisfied.

    Returns (paper_guard, incident_or_none, start_used).
    incident_or_none is (kind, detail) or None.

    Live-mode detection stays at least as strict as before: a START with
    live=True or execute_orders=True still yields paper_guard_inactive.
    A live process (start-live command or live_procs) never yields a
    passing guard.
    """
    cmd = cmd or ""
    live_procs = live_procs or []
    cmd_live = _cmd_is_live(cmd, live_procs)
    used = last_start if _start_belongs_to_process(last_start, process_start, start_grace) else None

    if used is not None:
        if not start_is_paper(used):
            detail = "last START live=%s execute_orders=%s mode=%s" % (
                used.get("live"), used.get("execute_orders"), used.get("mode"))
            return False, ("paper_guard_inactive", detail), used
        if cmd_live:
            # Stricter than START-only: a live process fails the guard
            # even if an older paper START is on disk. Incidents for a
            # live process are raised by the watchdog itself, unchanged.
            return False, None, used
        return True, None, used

    if cmd_live:
        return False, None, None

    if paper_alive and _cmd_is_paper(cmd):
        return True, None, None

    if paper_alive:
        return False, (
            "paper_guard_unknown",
            "paper process is up but no START line found in the journal "
            "and the command line is not start-paper",
        ), None

    return False, None, None

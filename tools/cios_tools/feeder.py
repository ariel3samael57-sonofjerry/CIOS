"""Feeder utilities for CIOS scheduler.
Provides idle checking, claimable job counting, top‑up decision logic,
fallback handling, and a simple file lock context manager.
All functions are pure Python and rely only on the standard library.
"""

import os
import sqlite3
import fcntl
from contextlib import contextmanager

def is_idle(db_path: str) -> bool:
    """Return True if the queue database has no pending jobs."""
    if not os.path.exists(db_path):
        return True
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM jobs WHERE status='pending'")
        (cnt,) = cur.fetchone()
        return cnt == 0
    finally:
        conn.close()

def claimable_count(db_path: str) -> int:
    """Count jobs marked as claimable (claimable=1)."""
    if not os.path.exists(db_path):
        return 0
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM jobs WHERE claimable=1")
        (cnt,) = cur.fetchone()
        return cnt
    finally:
        conn.close()

def need_top_up(count: int, threshold: int, cap: int) -> bool:
    """Determine whether a top‑up is required.
    Returns True if count is below the threshold and also below the cap.
    """
    return count < threshold and count < cap

def fallback_paper_work() -> None:
    """Placeholder for fallback paper‑work logic.
    In the real implementation this would trigger off‑chain actions.
    """
    # No‑op for test environment.
    return

@contextmanager
def flock(lock_path: str):
    """Simple file lock using fcntl.flock.
    Yields when the lock is acquired and releases on exit.
    """
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)

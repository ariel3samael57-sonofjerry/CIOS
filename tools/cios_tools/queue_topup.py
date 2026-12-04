"""Queue top-up utilities.

This module provides a pure‑function wrapper that expands a queue using the
``cios_queue_expand`` and ``cios_queue_planner`` helpers while applying three
behaviours required by the CIOS kernel:

* **Backup** – if the primary ``expand`` call raises an exception the planner
  fallback is used.
* **Deduplication by title** – tasks with identical ``title`` fields are
  collapsed to a single entry, preserving the first occurrence.
* **Per‑run cap** – the number of returned tasks never exceeds ``cap``.

All operations are side‑effect free and can be unit‑tested offline.
"""

from __future__ import annotations

from typing import Iterable, List, Dict, Any

# The actual implementations live in the kernel; they are imported lazily to
# keep this module importable in test environments that stub them out.
try:
    from cios_queue_expand import expand_queue  # type: ignore
except Exception:  # pragma: no cover
    expand_queue = None  # placeholder for test stubs

try:
    from cios_queue_planner import plan_queue  # type: ignore
except Exception:  # pragma: no cover
    plan_queue = None  # placeholder for test stubs

__all__ = ["topup_queue"]


def _dedupe_by_title(tasks: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return a list of tasks with duplicate ``title`` entries removed.

    The first task encountered for a given title is kept; later duplicates are
    discarded.  Titles are compared case‑sensitively.
    """
    seen = set()
    result: List[Dict[str, Any]] = []
    for task in tasks:
        title = task.get("title")
        if title is None or title in seen:
            continue
        seen.add(title)
        result.append(task)
    return result


def topup_queue(initial: Iterable[Dict[str, Any]], *, cap: int = 100) -> List[Dict[str, Any]]:
    """Expand a queue with backup, deduplication and a maximum size.

    Parameters
    ----------
    initial: iterable of task dicts
        The starting set of tasks to be expanded.
    cap: int, optional
        Upper bound on the number of tasks returned.  Defaults to ``100``.

    Returns
    -------
    list of dict
        The expanded, deduped task list respecting ``cap``.
    """
    # Primary expansion

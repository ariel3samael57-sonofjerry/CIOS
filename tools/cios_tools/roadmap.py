"""Roadmap utilities for CIOS tools.

Provides:
* generate_status(jobs): classify jobs into 'Now', 'Next', 'Later' based on priority.
* seed_research(jobs, priority=90): return jobs matching given priority for research seeding.
* harvest_proposals(proposals): flatten proposal dicts into a list of items.
"""

from __future__ import annotations

from typing import Iterable, List, Dict, Any


def generate_status(jobs: Iterable[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Classify jobs into Now/Next/Later.

    Jobs with priority >= 80 are 'Now', >= 50 are 'Next', else 'Later'.
    """
    now: List[Dict[str, Any]] = []
    next_: List[Dict[str, Any]] = []
    later: List[Dict[str, Any]] = []
    for job in jobs:
        prio = int(job.get("priority", 0))
        if prio >= 80:
            now.append(job)
        elif prio >= 50:
            next_.append(job)
        else:
            later.append(job)
    return {"Now": now, "Next": next_, "Later": later}


def seed_research(jobs: Iterable[Dict[str, Any]], priority: int = 90) -> List[Dict[str, Any]]:
    """Return jobs matching the given priority for research seeding."""
    return [job for job in jobs if int(job.get("priority", 0)) == priority]


def harvest_proposals(proposals: Iterable[Dict[str, Any]]) -> List[Any]:
    """Extract the 'item' field from proposal dicts, ignoring missing entries."""
    items: List[Any] = []
    for prop in proposals:
        if "item" in prop:
            items.append(prop["item"])
    return items
```

"""
Queue management utilities for priority inheritance.
Provides apply_children and add_job functions that ensure children of a
priority‑1 parent inherit priority 1 automatically.
"""

from __future__ import annotations

from typing import List, Dict, Any


class Job:
    """
    Minimal job representation used by the queue system.
    Attributes:
        priority (int): Execution priority, lower numbers run first.
        child_specs (List[Dict[str, Any]]): Specifications for child jobs.
        children (List[Job]): List of instantiated child jobs.
    """
    __slots__ = ("priority", "child_specs", "children")

    def __init__(self, priority: int = 0, child_specs: List[Dict[str, Any]] | None = None):
        self.priority: int = priority
        self.child_specs: List[Dict[str, Any]] = child_specs or []
        self.children: List[Job] = []

    def __repr__(self) -> str:
        return f"<Job priority={self.priority} children={len(self.children)}>"


def apply_children(parent: Job) -> List[Job]:
    """
    Instantiate child jobs for *parent* according to its ``child_specs``.
    If the parent has ``priority == 1`` the children inherit priority 1.
    Returns the list of created child Job objects.
    """
    created: List[Job] = []
    for spec in parent.child_specs:
        # Create child with supplied spec; default priority is taken from spec or 0.
        child = Job(**spec)  # type: ignore[arg-type]
        if parent.priority == 1:
            child.priority = 1
        created.append(child)
    parent.children.extend(created)
    return created


def add_job(queue: List[Job], job: Job) -> None:
    """
    Add *job* to *queue* respecting priority inheritance rules.
    If the job is a freshly split child of a priority‑1 parent, its priority
    is already set by ``apply_children``; otherwise the job retains its own
    priority.
    """
    queue.append(job)
    # Keep queue ordered by priority (lower first) without full sort for efficiency.
    i = len(queue) - 1
    while i > 0 and queue[i].priority < queue[i - 1].priority:
        queue[i], queue[i - 1] = queue[i - 1], queue[i]
        i -= 1

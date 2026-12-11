"""Borg IoT task scheduler with lifecycle hooks.

A Scheduler holds Task objects and executes them through run_task /
run_due. Every execution fires on_task_start before the task callable
runs and on_task_end after it finishes -- including when the callable
raises, in which case the task records state="failed" and the error,
and the scheduler itself does not crash. Hooks record lifecycle state
and timestamps on the task object.
"""

import time
from dataclasses import dataclass, field


@dataclass
class Task:
    """A schedulable unit of work."""
    name: str
    func: object
    interval: float = None        # seconds between runs; None = one-shot
    state: str = "pending"        # pending | running | done | failed
    started_at: float = None
    ended_at: float = None
    error: object = None
    runs: int = 0
    next_due: float = field(default_factory=time.time)


def on_task_start(task):
    """Called when a scheduled task starts executing."""
    task.state = "running"
    task.started_at = time.time()
    task.ended_at = None
    task.error = None
    task.runs += 1


def on_task_end(task):
    """Called when a scheduled task finishes executing (success or failure)."""
    task.ended_at = time.time()
    task.state = "failed" if task.error is not None else "done"
    if task.interval is not None:
        task.next_due = task.ended_at + task.interval


class Scheduler:
    """Minimal task scheduler firing the lifecycle hooks around execution."""

    def __init__(self):
        self.tasks = {}

    def add(self, task):
        self.tasks[task.name] = task
        return task

    def register(self, name, func, interval=None):
        return self.add(Task(name=name, func=func, interval=interval))

    def run_task(self, task):
        """Execute one task now; returns the task. Never raises for task errors."""
        on_task_start(task)
        try:
            task.func()
        except Exception as e:  # task failure is recorded, not propagated
            task.error = e
        finally:
            on_task_end(task)
        return task

    def run_due(self, now=None):
        """Execute every task whose next_due has arrived; returns tasks run."""
        now = time.time() if now is None else now
        ran = []
        for task in list(self.tasks.values()):
            if task.next_due <= now:
                self.run_task(task)
                ran.append(task)
                if task.interval is None:
                    task.next_due = float("inf")
        return ran

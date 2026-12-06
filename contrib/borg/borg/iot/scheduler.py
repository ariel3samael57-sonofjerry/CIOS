"""Borg IoT task scheduler hooks.

Lifecycle hooks fired by the Borg IoT scheduler around task execution.
They are intentionally no-ops for now; the Borg repair chain (gate #1878
cleared 2026-12-06) owns the real scheduling/logging integration.
"""


def on_task_start(task):
    """Called when a scheduled task starts executing."""
    pass


def on_task_end(task):
    """Called when a scheduled task finishes executing."""
    pass

def on_task_start(task):
    # print(task)
    # print("on_task_start")
    # print(task.get_task_info())
    # print("on_task_start")

def on_task_end(task):
    # print(task)
    # print("on_task_end")
    # print(task.get_task_info())
    # print("on_task_end")

<!-- drafted by the CIOS dev queue (job #1891, model tier mid); merged on green CI, reported -->
## Design

The Borg scheduler is designed to manage tasks efficiently within the CIOS operating system kernel. It includes hooks for task start and end events, currently implemented as empty functions. These hooks can be used to add logging, monitoring, or other functionality without modifying the core scheduling logic.

The `on_task_start` function is intended to execute when a task begins execution. Similarly, the `on_task_end` function is called when a task completes. Both functions include commented-out print statements that could be uncommented for debugging purposes. However, they are left as placeholders to allow for future integration of additional features without altering the existing task management processes.

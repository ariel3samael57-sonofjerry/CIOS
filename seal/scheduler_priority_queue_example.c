#include <stdio.h>
#include <stdlib.h>

// Define a simple task structure
typedef struct {
    int id;
    int priority;
} Task;

// Function to compare tasks based on priority
int compare_tasks(const void *a, const void *b) {
    Task *taskA = (Task *)a;
    Task *taskB = (Task *)b;
    return taskB->priority - taskA->priority; // Higher priority first
}

// Example usage of priority queue
void run_scheduler() {
    Task tasks[] = {{1, 3}, {2, 1}, {3, 2}};
    int num_tasks = sizeof(tasks) / sizeof(tasks[0]);

    // Sort tasks by priority
    qsort(tasks, num_tasks, sizeof(Task), compare_tasks);

    printf("Running tasks by priority:\n");
    for (int i = 0; i < num_tasks; i++) {
        printf("Task %d with priority %d\n", tasks[i].id, tasks[i].priority);
    }
}

int main() {
    run_scheduler();
    return 0;
}

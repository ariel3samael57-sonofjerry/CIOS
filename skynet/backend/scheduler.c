/*
 * Simple scheduler stub for Skynet C backend
 */

#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>

typedef struct {
    int id;
} task_t;

void* run_task(void* arg) {
    task_t* task = (task_t*)arg;
    printf("Running task %d\n", task->id);
    free(task);
    return NULL;
}

int schedule_tasks(int num_tasks) {
    pthread_t threads[num_tasks];
    for (int i = 0; i < num_tasks; i++) {
        task_t* task = malloc(sizeof(task_t));
        task->id = i;
        if (pthread_create(&threads[i], NULL, run_task, task) != 0) {
            perror("Failed to create thread");
            return -1;
        }
    }
    for (int i = 0; i < num_tasks; i++) {
        if (pthread_join(threads[i], NULL) != 0) {
            perror("Failed to join thread");
            return -1;
        }
    }
    return 0;
}


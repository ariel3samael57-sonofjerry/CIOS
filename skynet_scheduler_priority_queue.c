/*
 * Skynet Scheduler Priority Queue Stub
 *
 * This is a placeholder implementation of a priority queue for the Skynet scheduler.
 * It will be replaced by a real implementation as needed.
 */

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int priority;
    void* data;
} PriorityQueueItem;

typedef struct {
    PriorityQueueItem* items;
    size_t capacity;
    size_t size;
} PriorityQueue;

PriorityQueue* pq_create(size_t initial_capacity);
void pq_destroy(PriorityQueue* pq);
bool pq_is_empty(const PriorityQueue* pq);
void pq_push(PriorityQueue* pq, int priority, void* data);
void* pq_pop(PriorityQueue* pq);
int pq_size(const PriorityQueue* pq);

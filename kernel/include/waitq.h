#ifndef WAITQ_H
#define WAITQ_H

// Forward declaration of wait queue structure
struct wait_queue;

// Function to initialize a wait queue
void wait_queue_init(struct wait_queue *waitq);

// Function to add a task to the wait queue
void wait_queue_add(struct wait_queue *waitq);

// Function to remove a task from the wait queue
void wait_queue_remove(struct wait_queue *waitq);

// Function to sleep on a wait queue
void wait_queue_sleep(struct wait_queue *waitq);

#endif // WAITQ_H

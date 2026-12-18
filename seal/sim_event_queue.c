#include <stdint.h>

typedef struct {
    uint64_t head;
    uint64_t tail;
} sim_event_queue;

void sim_event_queue_step(sim_event_queue *q) {
    q->head = q->tail;
}

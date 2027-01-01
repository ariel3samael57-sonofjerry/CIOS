#include <stdint.h>
#include <stddef.h>

#define SIM_QUEUE_MAX 64

typedef struct {
    uint64_t timestamp;
    int event_type;
    uint32_t payload;
} sim_event_t;

typedef struct {
    sim_event_t events[SIM_QUEUE_MAX];
    size_t head;
    size_t tail;
    size_t count;
} sim_queue_t;

void sim_queue_init(sim_queue_t *q) {
    q->head = 0;
    q->tail = 0;
    q->count = 0;
}

int sim_queue_push(sim_queue_t *q, sim_event_t ev) {
    if (q->count >= SIM_QUEUE_MAX) return -1;
    q->events[q->tail] = ev;
    q->tail = (q->tail + 1) % SIM_QUEUE_MAX;
    q->count++;
    return 0;
}

int sim_queue_pop(sim_queue_t *q, sim_event_t *out) {
    if (q->count == 0) return -1;
    *out = q->events[q->head];
    q->head = (q->head + 1) % SIM_QUEUE_MAX;
    q->count--;
    return 0;
}

size_t sim_queue_size(const sim_queue_t *q) {
    return q->count;
}

int sim_queue_empty(const sim_queue_t *q) {
    return q->count == 0;
}

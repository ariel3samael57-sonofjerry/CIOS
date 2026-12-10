#include <stdint.h>

typedef struct { uint32_t type; uint64_t data; } event_t;
typedef struct { event_t *buf; size_t head, tail, cap; } eventq_t;

void skynet_sim_step(eventq_t *q) {
    if (!q || q->head == q->tail) return;
    event_t e = q->buf[q->head];
    q->head = (q->head + 1) % q->cap;
    (void)e;
}

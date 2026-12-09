#include <stdint.h>

typedef struct devent {
    uint64_t when;
    void *data;
    struct devent *next;
} devent_t;

typedef struct {
    devent_t *head;
} deque_t;

static inline void deque_init(deque_t *q) { q->head = 0; }
static inline void deque_push(deque_t *q, devent_t *e) {
    e->next = q->head; q->head = e;
}
static inline devent_t *deque_pop(deque_t *q) {
    devent_t *e = q->head; if (e) q->head = e->next; return e;
}

#ifndef SEAL_SIM_EVENT_QUEUE_H
#define SEAL_SIM_EVENT_QUEUE_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint64_t time;
    uint32_t type;
    uint32_t data;
} sim_event_t;

typedef struct {
    sim_event_t *buf;
    size_t cap;
    size_t head;
    size_t tail;
} sim_event_queue_t;

int sim_event_queue_init(sim_event_queue_t *q, sim_event_t *buf, size_t cap);
int sim_event_queue_push(sim_event_queue_t *q, const sim_event_t *e);
int sim_event_queue_pop(sim_event_queue_t *q, sim_event_t *e);

#endif

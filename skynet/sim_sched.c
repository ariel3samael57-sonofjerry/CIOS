#include <stdint.h>

typedef struct {
    uint64_t now;
    uint64_t interval;
    int active;
} sim_sched_t;

void sim_sched_init(sim_sched_t *s, uint64_t interval) {
    s->now = 0;
    s->interval = interval;
    s->active = 1;
}

int sim_sched_tick(sim_sched_t *s, uint64_t dt) {
    if (!s->active) return 0;
    s->now += dt;
    if (s->now >= s->interval) {
        s->now -= s->interval;
        return 1;
    }
    return 0;
}

void sim_sched_stop(sim_sched_t *s) {
    s->active = 0;
}

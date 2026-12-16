#include <stdint.h>

typedef struct {
    /* basic LCG step */
    uint64_t tick;
} sim_sched_t;

static inline void sim_step(sim_sched_t *s) {
    s->tick++;
}

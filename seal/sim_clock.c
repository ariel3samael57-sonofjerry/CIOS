#include <stdint.h>

typedef struct {
    uint64_t ticks;
    void (*step_cb)(void *);
    void *cb_ctx;
} sim_clock_t;

static void sim_clock_init(sim_clock_t *c, void (*cb)(void *), void *ctx) {
    c->ticks = 0;
    c->step_cb = cb;
    c->cb_ctx = ctx;
}

static void sim_clock_step(sim_clock_t *c) {
    c->ticks++;
    if (c->step_cb) c->step_cb(c->cb_ctx);
}

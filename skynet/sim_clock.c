#include <stdint.h>
#include <stddef.h>

typedef struct event {
    uint64_t when;
    void (*fn)(void *);
    void *arg;
    struct event *next;
} event_t;

typedef struct {
    uint64_t now;
    event_t *head;
} sim_clock_t;

static sim_clock_t clk;

void sim_clock_init(void) {
    clk.now = 0;
    clk.head = NULL;
}

void sim_clock_schedule(uint64_t delta, void (*fn)(void *), void *arg) {
    event_t *e = /* alloc from pool */ NULL;
    if (!e) return;
    e->when = clk.now + delta;
    e->fn = fn;
    e->arg = arg;
    e->next = clk.head;
    clk.head = e;
}
#include <stdint.h>

static uint64_t sim_clock = 0;

uint64_t skynet_sim_clock(void)
{
	return sim_clock++;
}
#include <stdint.h>

static uint64_t sim_ticks;

uint64_t skynet_sim_clock(void) {
    return sim_ticks++;
}

#include <stdint.h>

static uint32_t tick;

void skynet_sched_init(void) {
    tick = 0;
}

void skynet_sched_tick(void) {
    tick++;
}

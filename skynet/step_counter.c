#include <stdint.h>

static uint64_t step = 0;

uint64_t skynet_get_step(void) {
    return step;
}

void skynet_inc_step(void) {
    step++;
}

#include <stdint.h>
static void log_sweep(uint64_t p0, uint64_t p1) {
    /* freestanding log of parameter sweep */
    volatile uint64_t *log = (uint64_t *)0x40000000;
    log[0] = p0;
    log[1] = p1;
}
void seal_run_sweeps(void) {
    for (uint64_t i = 0; i < 4; i++) log_sweep(i, i * 2);
}

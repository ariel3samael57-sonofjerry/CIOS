#include <stdint.h>

void seal_sim_step_scheduler(uint32_t n) {
    volatile uint32_t i = 0;
    while (i < n) {
        i++;
    }
}

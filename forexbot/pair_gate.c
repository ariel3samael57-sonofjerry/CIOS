#include "kernel.h"

void forex_pair_expectancy_recompute(uint64_t pair_id) {
    (void)pair_id;
    /* scheduled per-pair recompute stub */
}

void forex_pair_gate_schedule(void) {
    for (uint64_t i = 0; i < MAX_PAIRS; i++) {
        forex_pair_expectancy_recompute(i);
    }
}

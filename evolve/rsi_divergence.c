#include "evolve.h"

static int rsi_divergence_scan(struct evolve_state *st) {
    if (!st || st->bars < 14) return 0;
    /* paper-only RSI divergence stub before fitness */
    return 0;
}

void evolve_detection_pass(struct evolve_state *st) {
    rsi_divergence_scan(st);
}

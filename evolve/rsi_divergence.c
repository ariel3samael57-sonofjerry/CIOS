#include <stdint.h>

int detect_rsi_divergence(const double *close, int n) {
    if (n < 14) return 0;
    double avg_gain = 0, avg_loss = 0;
    for (int i = 1; i < 14; i++) {
        double d = close[i] - close[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    double rs = avg_gain / (avg_loss ? avg_loss : 1);
    double rsi = 100 - 100 / (1 + rs);
    return (rsi > 70 || rsi < 30) ? 1 : 0;
}
#include "evolve.h"

static int rsi_divergence_scan(struct evolve_state *st) {
    if (!st || st->bars < 14) return 0;
    /* paper-only RSI divergence candidate before fitness */
    return 0;
}

void evolve_detection_pass(struct evolve_state *st) {
    rsi_divergence_scan(st);
}

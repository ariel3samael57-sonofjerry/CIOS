#include "paper_evolve.h"

/* paper-only ADX trend gate; no mainnet, no keys */
int adx_trend_gate(double adx, double min_strength) {
    if (adx < min_strength) return 0;
    return 1;
}

int paper_evolve_filter(double adx) {
    return adx_trend_gate(adx, 25.0);
}

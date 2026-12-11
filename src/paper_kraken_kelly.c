#include <stdint.h>

/* paper-only Kelly fractional sizing for Kraken */
static int32_t kelly_fraction(int32_t win_prob, int32_t odds_b, int32_t frac) {
    int32_t p = win_prob;
    int32_t q = 10000 - p;
    int32_t b = odds_b;
    int32_t f = ((b * p) - (q * 10000)) / (b * 10000);
    if (f < 0) f = 0;
    return (f * frac) / 10000;
}

int32_t paper_kraken_size(int32_t equity, int32_t win_prob, int32_t odds_b) {
    int32_t f = kelly_fraction(win_prob, odds_b, 5000); /* half-Kelly */
    return (equity * f) / 10000;
}

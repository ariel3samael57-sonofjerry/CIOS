#include "adx.h"

int regime_detect(double *prices, size_t n) {
    double adx = adx_filter(prices, n, 14);
    if (adx > 25.0) return 1; /* trending */
    return 0; /* ranging */
}

/* paper only; no live keys */

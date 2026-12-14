#include "pool.h"

static int donchian_breakout(const double *hi, const double *lo, size_t n, size_t p) {
    if (n < p) return 0;
    double up = hi[n-p], dn = lo[n-p];
    for (size_t i = n-p+1; i < n; ++i) { if (hi[i] > up) up = hi[i]; if (lo[i] < dn) dn = lo[i]; }
    return (hi[n-1] > up) ? 1 : (lo[n-1] < dn) ? -1 : 0;
}

__attribute__((constructor)) static void reg(void) { pool_register("donchian_breakout", donchian_breakout); }

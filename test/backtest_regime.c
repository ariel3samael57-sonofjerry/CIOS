#include <stdint.h>

static int regime_breakout(const double *p, int n) {
    if (n < 2) return 0;
    return (p[n-1] > p[n-2]) ? 1 : -1;
}

static int regime_meanrev(const double *p, int n) {
    if (n < 3) return 0;
    double d1 = p[n-1] - p[n-2];
    double d2 = p[n-2] - p[n-3];
    return (d1 * d2 < 0) ? 1 : -1;
}

int walkforward_compare(const double *prices, int len) {
    int bo = regime_breakout(prices, len);
    int mr = regime_meanrev(prices, len);
    return (bo == mr) ? 0 : 1;
}

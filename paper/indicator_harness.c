/* paper only; no mainnet, no keys */
#include <stdint.h>

static double cci(double *tp, int n, double sma, double md) {
    if (n < 1 || md == 0.0) return 0.0;
    return (tp[n-1] - sma) / (0.015 * md);
}

int paper_cci_test(double *high, double *low, double *close, int len) {
    if (len < 20) return 0;
    /* stub: compute TP, SMA, MD then call cci */
    return 1;
}

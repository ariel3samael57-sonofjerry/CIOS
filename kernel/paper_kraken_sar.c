#include <stdint.h>

static double sar_next(double high, double low, double sar, double af, double ep, int is_long) {
    double next = sar + af * (ep - sar);
    if (is_long) {
        if (low < next) next = low;
        if (high > ep) { ep = high; af = (af < 0.2) ? af + 0.02 : 0.2; }
    } else {
        if (high > next) next = high;
        if (low < ep) { ep = low; af = (af < 0.2) ? af + 0.02 : 0.2; }
    }
    return next;
}

int paper_kraken_sar_sim(double *prices, int n, double *stops) {
    if (n < 2) return 0;
    double af = 0.02, ep = prices[0], sar = prices[0];
    int is_long = 1;
    stops[0] = sar;
    for (int i = 1; i < n; i++) {
        sar = sar_next(prices[i], prices[i], sar, af, ep, is_long);
        stops[i] = sar;
        if (is_long && prices[i] < sar) { is_long = 0; af = 0.02; ep = prices[i]; }
        else if (!is_long && prices[i] > sar) { is_long = 1; af = 0.02; ep = prices[i]; }
    }
    return 1;
}

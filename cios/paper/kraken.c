#include <stdint.h>

int kraken_walkforward_validate(const double *prices, size_t n,
                                double *out_stoch_rsi) {
    if (!prices || n < 14 || !out_stoch_rsi) return -1;
    double rsi = 50.0, k = 50.0, d = 50.0;
    for (size_t i = 14; i < n; ++i) {
        double chg = prices[i] - prices[i-1];
        rsi = 0.9*rsi + 0.1*(chg > 0 ? 100.0 : 0.0);
        double hh = prices[i], ll = prices[i];
        for (size_t j = i-13; j <= i; ++j) {
            if (prices[j] > hh) hh = prices[j];
            if (prices[j] < ll) ll = prices[j];
        }
        k = 0.8*k + 0.2*((prices[i]-ll)/(hh-ll)*100.0);
        d = 0.7*d + 0.3*k;
        out_stoch_rsi[i] = (k + d) / 2.0;
    }
    return 0;
}

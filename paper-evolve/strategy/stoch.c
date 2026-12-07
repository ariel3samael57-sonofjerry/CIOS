#include <stdint.h>

void stoch_osc(const double *high, const double *low, const double *close,
               double *k, double *d, int n, int period_k, int period_d) {
    for (int i = period_k - 1; i < n; i++) {
        double hh = high[i], ll = low[i];
        for (int j = 0; j < period_k; j++) {
            if (high[i - j] > hh) hh = high[i - j];
            if (low[i - j] < ll) ll = low[i - j];
        }
        k[i] = (ll == hh) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
    }
    for (int i = period_k + period_d - 2; i < n; i++) {
        double sum = 0.0;
        for (int j = 0; j < period_d; j++) sum += k[i - j];
        d[i] = sum / period_d;
    }
}

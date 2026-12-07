#include <stdint.h>
/* paper evolve only; no mainnet, no keys */
static double stoch_osc(const double *high, const double *low, const double *close, int n, int p) {
    if (n < p) return 0.0;
    double hh = high[n-p], ll = low[n-p];
    for (int i = n-p+1; i < n; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double k = (close[n-1] - ll) / (hh - ll) * 100.0;
    return k < 0.0 ? 0.0 : (k > 100.0 ? 100.0 : k);
}

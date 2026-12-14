#include <stddef.h>

static double min_d(double a, double b) { return a < b ? a : b; }
static double max_d(double a, double b) { return a > b ? a : b; }

int stoch_cross(double closes[], double highs[], double lows[], size_t n, int k_period, int d_period) {
    if (n < (size_t)(k_period + d_period)) return 0;
    double hh = highs[n-1], ll = lows[n-1];
    for (int i = 1; i < k_period && i < (int)n; ++i) {
        hh = max_d(hh, highs[n-1-i]);
        ll = min_d(ll, lows[n-1-i]);
    }
    double k = (ll == hh) ? 50.0 : 100.0 * (closes[n-1] - ll) / (hh - ll);
    double prev_k = (ll == hh) ? 50.0 : 100.0 * (closes[n-2] - ll) / (hh - ll);
    return (prev_k <= 20.0 && k > 20.0) || (prev_k >= 80.0 && k < 80.0);
}

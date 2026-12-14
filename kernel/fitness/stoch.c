#include <stdint.h>

static double min_d(double a, double b) { return a < b ? a : b; }
static double max_d(double a, double b) { return a > b ? a : b; }

double stoch_osc_variant(const double *closes, const double *lows, const double *highs, int len, int period) {
    if (len < period || period < 2) return 0.0;
    double ll = lows[len-1], hh = highs[len-1];
    for (int i = 1; i < period && i < len; i++) {
        ll = min_d(ll, lows[len-1-i]);
        hh = max_d(hh, highs[len-1-i]);
    }
    double denom = hh - ll;
    if (denom == 0.0) return 50.0;
    return 100.0 * (closes[len-1] - ll) / denom;
}

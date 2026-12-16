static double sma(const double *x, int n, int p) {
  double s = 0.0; for (int i = n - p; i < n; i++) s += x[i]; return s / p;
}
void stoch_osc(const double *h, const double *l, const double *c, double *k, double *d, int n, int pK, int pD) {
  for (int i = pK - 1; i < n; i++) {
    double hh = h[i], ll = l[i];
    for (int j = i - pK + 1; j < i; j++) { if (h[j] > hh) hh = h[j]; if (l[j] < ll) ll = l[j]; }
    k[i] = 100.0 * (c[i] - ll) / (hh - ll);
  }
  for (int i = pK + pD - 2; i < n; i++) d[i] = sma(k, i + 1, pD);
}
#include <stddef.h>

bool stoch_crossover(double k, double d, double prev_k, double prev_d) {
    if (k > 80.0 && d > 80.0) return false;
    if (k < 20.0 && d < 20.0) return false;
    return (prev_k <= prev_d && k > d) || (prev_k >= prev_d && k < d);
}

double stoch_k(double close, double low, double high, int period) {
    if (high == low) return 50.0;
    return 100.0 * (close - low) / (high - low);
}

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

#include <stddef.h>

int stoch_crossover(const double *high, const double *low, const double *close,
                    size_t n, int k_period, int d_period) {
    if (n < (size_t)(k_period + d_period)) return 0;
    double k = 0.0, prev_k = 0.0, d = 0.0, prev_d = 0.0;
    for (size_t i = k_period - 1; i < n; ++i) {
        double hh = high[i], ll = low[i];
        for (size_t j = 1; j < (size_t)k_period; ++j) {
            if (high[i - j] > hh) hh = high[i - j];
            if (low[i - j] < ll) ll = low[i - j];
        }
        prev_k = k;
        k = ((close[i] - ll) / (hh - ll)) * 100.0;
        prev_d = d;
        d = (prev_d * (d_period - 1) + k) / d_period;
        if (prev_k < prev_d && k > d) return 1;
        if (prev_k > prev_d && k < d) return -1;
    }
    return 0;
}
#include <math.h>

int stoch_crossover(double closes[], double highs[], double lows[], int n, int period) {
    if (n < period) return 0;
    double hh = highs[n-1], ll = lows[n-1];
    for (int i = n-period; i < n; i++) {
        if (highs[i] > hh) hh = highs[i];
        if (lows[i] < ll) ll = lows[i];
    }
    double k = 100.0 * (closes[n-1] - ll) / (hh - ll);
    double prev_k = 100.0 * (closes[n-2] - ll) / (hh - ll);
    return (k > 80 && prev_k <= 80) || (k < 20 && prev_k >= 20);
}
double stoch_osc(double closes[], double lows[], double highs[], int n, int k, int d) {
  if (n < k) return 0.0;
  double ll = lows[n-k], hh = highs[n-k];
  for (int i = n-k+1; i < n; i++) {
    if (lows[i] < ll) ll = lows[i];
    if (highs[i] > hh) hh = highs[i];
  }
  double pk = (hh == ll) ? 50.0 : 100.0 * (closes[n-1] - ll) / (hh - ll);
  return pk;
}
/* paper-only stochastic oscillator with %D signal */
void stoch(const double *hi, const double *lo, const double *cl,
           double *pctk, double *pctd, int n, int m, int len) {
    for (int i = n - 1; i < len; i++) {
        double hh = hi[i], ll = lo[i];
        for (int j = 1; j < n; j++) {
            if (hi[i - j] > hh) hh = hi[i - j];
            if (lo[i - j] < ll) ll = lo[i - j];
        }
        pctk[i] = 100.0 * (cl[i] - ll) / (hh - ll);
    }
    for (int i = n + m - 2; i < len; i++) {
        double s = 0.0;
        for (int j = 0; j < m; j++) s += pctk[i - j];
        pctd[i] = s / m;
    }
}
#include <stdint.h>
int stoch_signal_cross(double k, double d, double *prev_k) {
    if (!prev_k) return 0;
    int cross = ((*prev_k <= d && k > d) || (*prev_k >= d && k < d));
    *prev_k = k;
    return cross;
}

/* paper-only; walk-forward */

static inline double stoch_k(double c, double h, double l, double hh, double ll) {
    double range = hh - ll;
    return range > 0.0 ? 100.0 * (c - ll) / range : 50.0;
}

void stoch_osc(double *k, double *d, const double *close, const double *high, const double *low, int n, int m) {
    double hh = high[0], ll = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    *k = stoch_k(close[n-1], high[n-1], low[n-1], hh, ll);
    *d = *k; /* signal line placeholder */
}

int stoch_cross(double* highs, double* lows, double* closes, int n, double* k, double* d) {
    if (n < 14) return 0;
    double hh = highs[n-1], ll = lows[n-1];
    for (int i = n-14; i < n; i++) { if (highs[i] > hh) hh = highs[i]; if (lows[i] < ll) ll = lows[i]; }
    *k = ((closes[n-1] - ll) / (hh - ll)) * 100.0;
    *d = *k * 0.3 + *d * 0.7; /* smoothed */
    return (*k > *d) ? 1 : ((*k < *d) ? -1 : 0);
}

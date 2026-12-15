#include <math.h>

double stoch_rsi(const double *rsi, int len, int k, int d) {
    if (len < k) return 0.0;
    double min_r = rsi[len-k], max_r = rsi[len-k];
    for (int i = len-k+1; i < len; i++) {
        if (rsi[i] < min_r) min_r = rsi[i];
        if (rsi[i] > max_r) max_r = rsi[i];
    }
    double stoch = (max_r > min_r) ? (rsi[len-1] - min_r) / (max_r - min_r) * 100.0 : 50.0;
    return stoch;
}
#include <stddef.h>

static double minv(const double *a, int n) {
  double m = a[0];
  for (int i = 1; i < n; i++) if (a[i] < m) m = a[i];
  return m;
}
static double maxv(const double *a, int n) {
  double m = a[0];
  for (int i = 1; i < n; i++) if (a[i] > m) m = a[i];
  return m;
}

int stoch_rsi_crossover(const double *rsi, int len, int k, double *out) {
  if (len < k + 1 || k < 2) return 0;
  double lo = minv(rsi + len - k, k);
  double hi = maxv(rsi + len - k, k);
  if (hi == lo) { *out = 0.5; return 0; }
  double stoch = (rsi[len-1] - lo) / (hi - lo);
  double prev = (rsi[len-2] - lo) / (hi - lo);
  if (prev <= 0.2 && stoch > 0.2) { *out = stoch; return 1; }
  if (prev >= 0.8 && stoch < 0.8) { *out = stoch; return -1; }
  *out = stoch;
  return 0;
}
#include <stdint.h>

/* paper-only stochastic RSI crossover */
int stoch_rsi_cross(uint64_t k, uint64_t d) {
    static uint64_t prev_k = 0, prev_d = 0;
    int cross = 0;
    if (prev_k <= prev_d && k > d) cross = 1;
    if (prev_k >= prev_d && k < d) cross = -1;
    prev_k = k;
    prev_d = d;
    return cross;
}
double stoch_rsi_crossover(double rsi_k, double rsi_d, double prev_k, double prev_d) {
    if (rsi_k > rsi_d && prev_k <= prev_d) return 1.0;
double stoch_rsi_crossover(const double *rsi, size_t len, double k, double d) {
    if (len < 14) return 0.0;
    double min_r = rsi[len-14], max_r = rsi[len-14];
    for (size_t i = len-13; i < len; ++i) {
        if (rsi[i] < min_r) min_r = rsi[i];
        if (rsi[i] > max_r) max_r = rsi[i];
    }
    double stoch = (max_r > min_r) ? (rsi[len-1] - min_r) / (max_r - min_r) * 100.0 : 50.0;
    double signal = stoch * k + d * 50.0; /* simple crossover proxy */
    return (stoch > signal) ? 1.0 : -1.0;
}

double stoch_rsi_crossover(double rsi[], int len, int period) {
    if (len < period) return 0.0;
    double min_r = rsi[len-1], max_r = rsi[len-1];
    for (int i = len-period; i < len; i++) {
        if (rsi[i] < min_r) min_r = rsi[i];
        if (rsi[i] > max_r) max_r = rsi[i];
    }
    double stoch = (max_r > min_r) ? (rsi[len-1] - min_r) / (max_r - min_r) : 0.5;
    return (stoch > 0.8) ? 1.0 : (stoch < 0.2) ? -1.0 : 0.0;
}

    if (rsi_k < rsi_d && prev_k >= prev_d) return -1.0;
    return 0.0;
}

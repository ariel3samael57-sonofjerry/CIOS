#include <stddef.h>

void aroon(const double *high, const double *low, double *up, double *down, size_t n, size_t period) {
    if (!high || !low || !up || !down || n < period || period == 0) return;
    for (size_t i = period - 1; i < n; ++i) {
        size_t since_high = 0, since_low = 0;
        double max_h = high[i], min_l = low[i];
        for (size_t j = 0; j < period; ++j) {
            if (high[i - j] > max_h) { max_h = high[i - j]; since_high = j; }
            if (low[i - j] < min_l) { min_l = low[i - j]; since_low = j; }
        }
        up[i] = ((period - (double)since_high) / period) * 100.0;
        down[i] = ((period - (double)since_low) / period) * 100.0;
    }
}
#include <stddef.h>

double aroon_osc(double *high, double *low, size_t n, int p) {
  if (!high || !low || n < (size_t)p) return 0.0;
  size_t up = 0, dn = 0;
  for (int i = 0; i < p && i < (int)n; ++i) {
    if (high[n-1-i] >= high[n-1-up]) up = i;
    if (low[n-1-i] <= low[n-1-dn]) dn = i;
  }
  return ((p - (double)up) - (p - (double)dn)) / p * 100.0;
}


double aroon_oscillator(const double *high, const double *low, size_t len, size_t period) {
    if (len < period || period == 0) return 0.0;
    size_t up = 0, down = 0;
    double max_h = high[len - period];
    double min_l = low[len - period];
    for (size_t i = 1; i < period; ++i) {
        size_t idx = len - period + i;
        if (high[idx] > max_h) { max_h = high[idx]; up = i; }
        if (low[idx] < min_l) { min_l = low[idx]; down = i; }
    }
    double a_up = ((period - 1 - up) / (double)period) * 100.0;
    double a_down = ((period - 1 - down) / (double)period) * 100.0;
    return a_up - a_down;
}

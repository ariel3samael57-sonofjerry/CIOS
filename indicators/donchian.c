#include <stddef.h>

void donchian(const double *high, const double *low, size_t n,
              double *upper, double *lower, double *mid, size_t len) {
    if (!high || !low || !upper || !lower || !mid || n == 0 || len < n)
        return;
    for (size_t i = 0; i < len; ++i) {
        if (i < n - 1) {
            upper[i] = lower[i] = mid[i] = 0.0;
            continue;
        }
        double hi = high[i];
        double lo = low[i];
        for (size_t j = 1; j < n; ++j) {
            if (high[i - j] > hi) hi = high[i - j];
            if (low[i - j] < lo) lo = low[i - j];
        }
        upper[i] = hi;
        lower[i] = lo;
        mid[i] = (hi + lo) * 0.5;
    }
}
int donchian_breakout(const int *high, const int *low, int n, int close) {
  int hh = high[0], ll = low[0];
  for (int i = 1; i < n; i++) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
  if (close > hh) return 1; if (close < ll) return -1; return 0;
}

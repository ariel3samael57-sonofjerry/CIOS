#include <stddef.h>

void donchian_breakout(const double *high, const double *low, const double *close,
                       int n, int len, int *signal) {
    for (int i = n; i < len; i++) {
        double upper = high[i];
        double lower = low[i];
        for (int j = 1; j < n; j++) {
            if (high[i - j] > upper) upper = high[i - j];
            if (low[i - j] < lower) lower = low[i - j];
        }
        if (close[i] > upper) signal[i] = 1;
        else if (close[i] < lower) signal[i] = -1;
        else signal[i] = 0;
    }
}

void donchian(const double *hi, const double *lo, int p, double *up, double *dn, int n) {
  for (int i = p - 1; i < n; i++) {
    double mx = hi[i], mn = lo[i];
    for (int j = 1; j < p; j++) {
      if (hi[i - j] > mx) mx = hi[i - j];
      if (lo[i - j] < mn) mn = lo[i - j];
    }
    up[i] = mx;
    dn[i] = mn;
  }
}

double donchian_upper(const double *high, size_t len, int period) {
    if (len < (size_t)period) return 0.0;
    double m = high[len - period];
    for (int i = 1; i < period; i++) if (high[len - i] > m) m = high[len - i];
    return m;
}

double donchian_lower(const double *low, size_t len, int period) {
    if (len < (size_t)period) return 0.0;
    double m = low[len - period];
    for (int i = 1; i < period; i++) if (low[len - i] < m) m = low[len - i];
    return m;
}

int donchian_breakout(const double *close, size_t len, int period) {
    if (len < (size_t)period + 1) return 0;
    return (close[len-1] > donchian_upper(close, len-1, period)) ? 1 :
           (close[len-1] < donchian_lower(close, len-1, period)) ? -1 : 0;
}

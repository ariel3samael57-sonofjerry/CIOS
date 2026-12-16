#include <stdint.h>

static inline int32_t aroon_up(const int32_t *high, int n, int period) {
    int since = 0;
    for (int i = 0; i < period; i++) if (high[n-i] > high[n-since]) since = i;
    return ((period - since) * 100) / period;
}

static inline int32_t aroon_down(const int32_t *low, int n, int period) {
    int since = 0;
    for (int i = 0; i < period; i++) if (low[n-i] < low[n-since]) since = i;
    return ((period - since) * 100) / period;
}

int32_t aroon_osc(const int32_t *high, const int32_t *low, int n, int period) {
    return aroon_up(high, n, period) - aroon_down(low, n, period);
}
int aroon_crossover(const double *high, const double *low, int n, int p) {
  if (n < p) return 0;
double aroon_oscillator(const double *high, const double *low, int period, int idx) {
    if (idx < period) return 0.0;
    int high_idx = idx;
    int low_idx = idx;
    for (int i = idx - period + 1; i <= idx; i++) {
        if (high[i] > high[high_idx]) high_idx = i;
        if (low[i] < low[low_idx]) low_idx = i;
    }
    double aroon_up = ((period - (idx - high_idx)) / (double)period) * 100.0;
    double aroon_down = ((period - (idx - low_idx)) / (double)period) * 100.0;
    return aroon_up - aroon_down;
}

  int since_h = 0, since_l = 0;
  double max_h = high[n-p], min_l = low[n-p];
  for (int i = n-p+1; i < n; ++i) {
    if (high[i] > max_h) { max_h = high[i]; since_h = 0; } else ++since_h;
    if (low[i] < min_l) { min_l = low[i]; since_l = 0; } else ++since_l;
  }
  double up = 100.0 * (p - since_h) / p;
  double dn = 100.0 * (p - since_l) / p;
  return (up > dn && up - dn > 10.0) ? 1 : (dn > up && dn - up > 10.0) ? -1 : 0;
}
/* paper only */
static double aroon(double *h, double *l, int p, int n) {
    int hu = 0, hd = 0; double mh = h[0], ml = l[0];
    for (int i = 1; i < n && i <= p; ++i) {
        if (h[i] > mh) { mh = h[i]; hu = i; }
        if (l[i] < ml) { ml = l[i]; hd = i; }
    }
    double up = ((p - hu) * 100.0) / p;
    double dn = ((p - hd) * 100.0) / p;
    return up - dn;
}

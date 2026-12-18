#include <stdint.h>

static inline int32_t aroon_up(const int32_t *high, int32_t n, int32_t len) {
    if (n <= 0 || len < n) return 0;
    int32_t since = 0;
    int32_t maxv = high[len - n];
    for (int32_t i = 1; i < n; ++i) {
        if (high[len - n + i] > maxv) { maxv = high[len - n + i]; since = i; }
    }
    return ((n - since) * 100) / n;
}

static inline int32_t aroon_down(const int32_t *low, int32_t n, int32_t len) {
    if (n <= 0 || len < n) return 0;
    int32_t since = 0;
    int32_t minv = low[len - n];
    for (int32_t i = 1; i < n; ++i) {
        if (low[len - n + i] < minv) { minv = low[len - n + i]; since = i; }
    }
    return ((n - since) * 100) / n;
}

int32_t aroon_osc(const int32_t *high, const int32_t *low, int32_t n, int32_t len) {
    return aroon_up(high, n, len) - aroon_down(low, n, len);
}
#include <stddef.h>

void aroon_osc(const double *high, const double *low, size_t len, int period,
               double *up, double *down, double *osc) {
    if (!high || !low || !up || !down || !osc || len < (size_t)period || period <= 0)
        return;
    for (size_t i = (size_t)period; i < len; ++i) {
        double max_h = high[i], min_l = low[i];
        int since_h = 0, since_l = 0;
        for (int j = 0; j < period; ++j) {
            if (high[i - j] > max_h) { max_h = high[i - j]; since_h = j; }
            if (low[i - j] < min_l) { min_l = low[i - j]; since_l = j; }
        }
        up[i] = ((period - since_h) * 100.0) / period;
        down[i] = ((period - since_l) * 100.0) / period;
        osc[i] = up[i] - down[i];
    }
}
double cios_aroon(double *high, double *low, int len, int period) {
  if (len < period || period <= 0) return 0.0;
  int since_h = 0, since_l = 0;
  double mh = high[len - period];
  double ml = low[len - period];
  for (int i = len - period + 1; i < len; ++i) {
    if (high[i] >= mh) { mh = high[i]; since_h = len - 1 - i; }
    if (low[i] <= ml) { ml = low[i]; since_l = len - 1 - i; }
  }
  double up = ((period - since_h) * 100.0) / period;
  double dn = ((period - since_l) * 100.0) / period;
  return up - dn;
}

static inline int stoch_xover(const int *hi, const int *lo, const int *cl, int n, int *k, int *d) {
  if (n < 14) return 0;
  int hh = hi[n-14], ll = lo[n-14];
  for (int i = n-13; i < n; i++) { if (hi[i] > hh) hh = hi[i]; if (lo[i] < ll) ll = lo[i]; }
  int num = cl[n-1] - ll, den = hh - ll;
  *k = den ? (100 * num) / den : 50;
  static int ks[3]; ks[0] = ks[1]; ks[1] = ks[2]; ks[2] = *k;
  *d = (ks[0] + ks[1] + ks[2]) / 3;
  return (*k > *d && ks[1] <= ks[0]) ? 1 : (*k < *d && ks[1] >= ks[0]) ? -1 : 0;
}
#include <stdint.h>

typedef struct {
    double k;
    double d;
} StochResult;

StochResult stoch_osc(const double *close, const double *high, const double *low,
                      size_t n, size_t period, size_t smooth_k, size_t smooth_d) {
    StochResult res = {0.0, 0.0};
    if (n < period || period == 0 || smooth_k == 0 || smooth_d == 0) return res;
    if (n < smooth_k || n < smooth_d) return res;

    double hh = 0.0, ll = 0.0;
    for (size_t i = 0; i < period; i++) {
        if (high[n - period + i] > hh) hh = high[n - period + i];
        if (low[n - period + i] < ll) ll = low[n - period + i];
    }

    double raw_k = (hh == ll) ? 50.0 : ((close[n-1] - ll) / (hh - ll)) * 100.0;

    double sum_k = 0.0;
    for (size_t i = 0; i < smooth_k; i++) {
        size_t idx = n - smooth_k + i;
        double hh_i = 0.0, ll_i = 0.0;
        for (size_t j = 0; j < period; j++) {
            if (high[idx - period + 1 + j] > hh_i) hh_i = high[idx - period + 1 + j];
            if (low[idx - period + 1 + j] < ll_i) ll_i = low[idx - period + 1 + j];
        }
        double rk = (hh_i == ll_i) ? 50.0 : ((close[idx] - ll_i) / (hh_i - ll_i)) * 100.0;
        sum_k += rk;
    }
    res.k = sum_k / (double)smooth_k;

    double sum_d = 0.0;
    for (size_t i = 0; i < smooth_d; i++) {
        size_t idx = n - smooth_d + i;
        double sum_k_i = 0.0;
        for (size_t j = 0; j < smooth_k; j++) {
            size_t k_idx = idx - smooth_k + 1 + j;
            double hh_j = 0.0, ll_j = 0.0;
            for (size_t m = 0; m < period; m++) {
                if (high[k_idx - period + 1 + m] > hh_j) hh_j = high[k_idx - period + 1 + m];
                if (low[k_idx - period + 1 + m] < ll_j) ll_j = low[k_idx - period + 1 + m];
            }
            double rk_j = (hh_j == ll_j) ? 50.0 : ((close[k_idx] - ll_j) / (hh_j - ll_j)) * 100.0;
            sum_k_i += rk_j;
        }
        sum_d += sum_k_i / (double)smooth_k;
    }
    res.d = sum_d / (double)smooth_d;
    return res;
}

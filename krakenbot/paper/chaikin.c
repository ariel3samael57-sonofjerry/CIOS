#include <stddef.h>
double chaikin_mf(const double *high, const double *low, const double *close, const double *vol, size_t n, size_t period) {
  if (!n || period > n) return 0.0;
  double sum_ad = 0.0, sum_v = 0.0;
  for (size_t i = n - period; i < n; ++i) {
    double mfm = (high[i] == low[i]) ? 0.0 : (((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i]));
    sum_ad += mfm * vol[i];
    sum_v += vol[i];
  }
  return sum_v ? sum_ad / sum_v : 0.0;
}

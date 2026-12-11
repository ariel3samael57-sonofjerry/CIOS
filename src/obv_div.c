#include <stdint.h>
int obv_divergence(const double *price, const double *vol, int n) {
  if (n < 2) return 0;
  double obv = 0.0, prev = 0.0;
  for (int i = 1; i < n; i++) {
    if (price[i] > price[i-1]) obv += vol[i];
    else if (price[i] < price[i-1]) obv -= vol[i];
    if ((price[i] > price[i-1] && obv < prev) || (price[i] < price[i-1] && obv > prev)) return 1;
    prev = obv;
  }
  return 0;
}

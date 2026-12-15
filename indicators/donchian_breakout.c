#include <stddef.h>

double donchian_breakout(const double *high, const double *low, const double *close, size_t len, size_t period) {
  if (len < period || period == 0) return 0.0;
  double upper = high[0];
  double lower = low[0];
  for (size_t i = 1; i < period; ++i) {
    if (high[i] > upper) upper = high[i];
    if (low[i] < lower) lower = low[i];
  }
  if (close[len-1] > upper) return 1.0;
  if (close[len-1] < lower) return -1.0;
  return 0.0;
}
#include "indicators.h"

int donchian_breakout(const double *high, const double *low, const double *close,
                      int len, int period, int *signal) {
    if (len < period || period < 2) return -1;
    double up = high[0], dn = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > up) up = high[i];
        if (low[i] < dn) dn = low[i];
    }
    *signal = 0;
    if (close[len-1] > up) *signal = 1;
    else if (close[len-1] < dn) *signal = -1;
    return 0;
}

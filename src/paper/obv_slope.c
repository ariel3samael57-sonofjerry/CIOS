int obv_slope_filter(const int *close, const int *vol, int n) {
  if (n < 2) return 0;
  int obv = 0;
  for (int i = 1; i < n; ++i) {
    if (close[i] > close[i-1]) obv += vol[i];
    else if (close[i] < close[i-1]) obv -= vol[i];
  }
  int prev_obv = 0;
  for (int i = 1; i < n-1; ++i) {
    if (close[i] > close[i-1]) prev_obv += vol[i];
    else if (close[i] < close[i-1]) prev_obv -= vol[i];
  }
  return obv > prev_obv;
}
#include <stdint.h>

/* paper-only OBV slope filter for strategy signals */
int32_t obv_slope_filter(int32_t obv_delta, int32_t threshold) {
    if (obv_delta > threshold) return 1;
    if (obv_delta < -threshold) return -1;
    return 0;
}

static int32_t obv_prev;
static int32_t obv_slope;

int obv_slope_filter(int32_t close, int32_t vol) {
    static int32_t prev_close = 0;
    if (prev_close == 0) {
        prev_close = close;
        obv_prev = 0;
        return 0;
    }
    int32_t delta = (close > prev_close) ? vol : -vol;
    int32_t obv = obv_prev + delta;
    obv_slope = obv - obv_prev;
    obv_prev = obv;
    prev_close = close;
    return obv_slope > 0;
}

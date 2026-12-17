double obv(double close, double prev_close, double volume, double prev_obv) {
	if (close > prev_close) return prev_obv + volume;
	if (close < prev_close) return prev_obv - volume;
	return prev_obv;
}
int obv_compute(const double *close, const double *vol, int n, double *out) {
  if (n <= 0) return 0;
  out[0] = vol[0];
  for (int i = 1; i < n; i++) {
    if (close[i] > close[i-1]) out[i] = out[i-1] + vol[i];
    else if (close[i] < close[i-1]) out[i] = out[i-1] - vol[i];
    else out[i] = out[i-1];
  }
  return n;
}
#include <stdint.h>

/* paper-only OBV; no mainnet, no keys */
int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev_obv + (int64_t)vol;
    if (close < prev_close) return prev_obv - (int64_t)vol;
    return prev_obv;
}
#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev_obv + (int64_t)vol;
    if (close < prev_close) return prev_obv - (int64_t)vol;
    return prev_obv;
}
#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev_obv + (int64_t)vol;
    if (close < prev_close) return prev_obv - (int64_t)vol;
    return prev_obv;
}

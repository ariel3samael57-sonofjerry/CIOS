#include <stddef.h>

double cios_obv(const double *close, const double *vol, size_t n) {
    if (!close || !vol || n == 0) return 0.0;
    double obv = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (close[i] > close[i-1]) obv += vol[i];
        else if (close[i] < close[i-1]) obv -= vol[i];
    }
    return obv;
}
/* paper-only OBV; freestanding C11 */
double cios_obv(double close, double prev_close, double vol, double prev_obv) {
double cios_obv(double close, double prev_close, double volume, double prev_obv) {
    if (close > prev_close) {
        return prev_obv + volume;
    } else if (close < prev_close) {
        return prev_obv - volume;
    }
    return prev_obv;
}

    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
int obv(const double *close, const double *vol, double *out, int len) {
  if (len <= 0) return 0;
  out[0] = vol[0];
  for (int i = 1; i < len; ++i) {
    if (close[i] > close[i-1]) out[i] = out[i-1] + vol[i];
    else if (close[i] < close[i-1]) out[i] = out[i-1] - vol[i];
    else out[i] = out[i-1];
  }
  return 1;
}
int obv_confirm(int close, int vol, int prev_close, int prev_obv) {
    if (close > prev_close) return prev_obv + vol;
int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) {
        return prev_obv + (int64_t)volume;
    } else if (close < prev_close) {
        return prev_obv - (int64_t)volume;
    }
    return prev_obv;
}

    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
/* paper only */
double cios_obv(double close, double prev_close, double vol, double prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
	if (close > prev_close) return prev_obv + (int64_t)vol;
	if (close < prev_close) return prev_obv - (int64_t)vol;
	return prev_obv;
}

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
	if (close > prev_close) return prev_obv + (int64_t)vol;
	if (close < prev_close) return prev_obv - (int64_t)vol;
	return prev_obv;
}
#include <stdint.h>

double cios_obv(double close, double prev_close, double vol, double prev_obv) {
	if (close > prev_close) return prev_obv + vol;
	if (close < prev_close) return prev_obv - vol;
	return prev_obv;
}

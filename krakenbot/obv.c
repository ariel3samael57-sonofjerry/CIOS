#include <stdint.h>

double obv_stub(double close, double volume, double prev_obv, double prev_close) {
	if (close > prev_close) return prev_obv + volume;
	if (close < prev_close) return prev_obv - volume;
	return prev_obv;
}

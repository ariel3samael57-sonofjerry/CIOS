int obv_update(int close, int volume, int prev_close, int prev_obv) {
    if (close > prev_close) return prev_obv + volume;
    if (close < prev_close) return prev_obv - volume;
    return prev_obv;
}
#include <stdint.h>

double cios_obv(double close, double prev_close, double vol, double prev_obv) {
	if (close > prev_close) return prev_obv + vol;
	if (close < prev_close) return prev_obv - vol;
	return prev_obv;
}

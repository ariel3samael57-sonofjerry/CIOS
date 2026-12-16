#include <stddef.h>

double obv(const double *close, const double *volume, size_t len) {
    if (!close || !volume || len == 0) return 0.0;
    double res = 0.0;
    for (size_t i = 1; i < len; ++i) {
        if (close[i] > close[i-1]) res += volume[i];
        else if (close[i] < close[i-1]) res -= volume[i];
    }
    return res;
}
#include <stdint.h>

int64_t obv(int64_t prev_obv, int64_t close, int64_t prev_close, int64_t volume) {
	if (close > prev_close) return prev_obv + volume;
	if (close < prev_close) return prev_obv - volume;
	return prev_obv;
}

double obv_update(double price, double vol, double prev_price, double prev_obv) {
    if (price > prev_price) return prev_obv + vol;
    if (price < prev_price) return prev_obv - vol;
    return prev_obv;
}
#include <stdint.h>

double obv_stub(double close, double volume, double prev_obv, double prev_close) {
	if (close > prev_close) return prev_obv + volume;
	if (close < prev_close) return prev_obv - volume;
	return prev_obv;
}

#include "evolve.h"

double obv_filter(double close, double prev_close, double vol, double prev_obv) {
	if (close > prev_close) return prev_obv + vol;
	if (close < prev_close) return prev_obv - vol;
	return prev_obv;
}

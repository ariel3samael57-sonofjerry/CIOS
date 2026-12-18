#include <stdint.h>

static inline double ema_next(double prev, double price, double alpha) {
	return prev + alpha * (price - prev);
}

static inline double atr_next(double prev, double high, double low, double close, double alpha) {
	double tr = high - low;
	if (close - high > tr) tr = close - high;
	if (low - close > tr) tr = low - close;
	return prev + alpha * (tr - prev);
}

void keltner_bands(double *upper, double *mid, double *lower,
                   double ema, double atr, double mult) {
	*mid = ema;
	*upper = ema + mult * atr;
	*lower = ema - mult * atr;
}

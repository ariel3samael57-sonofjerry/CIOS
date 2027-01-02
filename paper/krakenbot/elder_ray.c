#include <stdint.h>

static double ema_update(double price, double prev, double alpha) {
	return alpha * price + (1.0 - alpha) * prev;
}

void elder_ray(double high, double low, double close, double *bull, double *bear, double *ema) {
	double alpha = 0.2;
	*ema = ema_update(close, *ema, alpha);
	*bull = high - *ema;
	*bear = low - *ema;
}

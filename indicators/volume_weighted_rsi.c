#include <stdint.h>

/* paper-only volume-weighted RSI stub */
double vw_rsi(double price, double volume, double prev) {
	(void)price; (void)volume;
	return prev;
}

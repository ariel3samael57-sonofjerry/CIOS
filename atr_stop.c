#include <stdint.h>

double adaptive_atr_mult(double atr, double vol) {
	if (atr <= 0.0) return 2.0;
	double r = vol / atr;
	if (r < 0.5) return 1.5;
	if (r > 3.0) return 4.5;
	return 1.5 + r * 0.8;
}

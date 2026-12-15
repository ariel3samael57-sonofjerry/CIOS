#include <stdint.h>

static double kelly(double p, double b) {
	if (b <= 0.0) return 0.0;
	return p - (1.0 - p) / b;
}

double kelly_simulate(double p, double b, uint32_t trials) {
	double f = kelly(p, b);
	return (f > 0.0 && f < 1.0) ? f : 0.0;
}

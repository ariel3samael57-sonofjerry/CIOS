#include <stdint.h>

/* paper only; simulation */
double paper_kelly_fraction(double p, double b) {
	if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
	double q = 1.0 - p;
	return (p * b - q) / b;
}

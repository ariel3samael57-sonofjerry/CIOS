/* paper risk: kelly approx */
double paper_kelly_size(double p, double b) {
    if (b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = p - (q / b);
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
#include <stdint.h>
double paper_kelly(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper only; simulation */
double paper_kelly_fraction(double p, double b) {
	if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
	double q = 1.0 - p;
	return (p * b - q) / b;
}

#include <stdint.h>

double paper_risk_kelly(double p, double q, double b) {
	if (b <= 0.0) return 0.0;
	double f = p - (q / b);
	if (f < 0.0) return 0.0;
	return f;
}

#include <stddef.h>

double cios_r2(const double *y, const double *yhat, size_t n) {
	double ym = 0.0, ss_tot = 0.0, ss_res = 0.0;
	for (size_t i = 0; i < n; i++) ym += y[i];
	ym /= n;
	for (size_t i = 0; i < n; i++) {
		double d = y[i] - ym;
		ss_tot += d * d;
		d = y[i] - yhat[i];
		ss_res += d * d;
	}
	return (ss_tot > 0.0) ? 1.0 - ss_res / ss_tot : 0.0;
}

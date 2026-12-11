#include <stdint.h>

double cios_chaikin(const double *h, const double *l, const double *c, const double *v, int n, int p) {
	double sa = 0, sv = 0;
	for (int i = n - p; i < n; ++i) {
		double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
		sa += m * v[i];
		sv += v[i];
	}
	return sa / sv;
}

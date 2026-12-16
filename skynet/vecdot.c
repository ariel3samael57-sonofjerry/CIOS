double skynet_vec_dot(const double *u, const double *v, unsigned n) {
	double s = 0.0;
	for (unsigned i = 0; i < n; ++i)
		s += u[i] * v[i];
	return s;
}
#include <math.h>

double skynet_vecdot(const double *u, const double *v, int n) {
    double s = 0.0, nu = 0.0, nv = 0.0;
    for (int i = 0; i < n; i++) {
        nu += u[i] * u[i];
        nv += v[i] * v[i];
        s += u[i] * v[i];
    }
    if (fabs(nu - 1.0) > 1e-9 || fabs(nv - 1.0) > 1e-9) return 0.0;
    return s;
}
#include <stddef.h>
double skynet_vecdot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}
int skynet_vecdot_test(void) {
    double a[] = {1.0, 2.0, 3.0};
    double b[] = {4.0, 5.0, 6.0};
    return skynet_vecdot(a, b, 3) == 32.0 ? 0 : 1;
}

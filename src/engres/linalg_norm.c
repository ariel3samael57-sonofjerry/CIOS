#include <stdint.h>

enum unit { UNIT_NONE=0, UNIT_M=1, UNIT_KG=2 };

static int unit_check(enum unit a, enum unit b) {
	return a == b ? 0 : -1;
}

double linalg_norm(const double *v, int n, enum unit u) {
	if (unit_check(u, UNIT_NONE) != 0) return -1.0;
	double s = 0.0;
	for (int i = 0; i < n; i++) {
		double x = v[i];
		s += x * x;
	}
	return s;
}

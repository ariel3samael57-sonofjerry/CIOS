#include <stdint.h>

double linalg_det2(double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
double det(double *m, int n) {
  if (n == 1) return m[0];
  if (n == 2) return m[0]*m[3] - m[1]*m[2];
  double d = 0; int s = 1;
  for (int i = 0; i < n; i++) {
    /* minor omitted for minimal patch; expand in next */
  }
  return d;
}
#include <stddef.h>

double det2x2(const double m[4]) {
    return m[0]*m[3] - m[1]*m[2];
}

int test_det2x2(void) {
    double m[4] = {1.0, 2.0, 3.0, 4.0};
    return det2x2(m) == -2.0 ? 0 : 1;
}
#include <stdint.h>

double det2x2(double m[2][2]) {
	return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
double skynet_linalg_det2(double a, double b, double c, double d) {
    return a * d - b * c;
}
#include <stdint.h>

double skynet_linalg_det2(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
#include <stddef.h>

static double det2(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}

static const double tests[2][2][2] = {
    {{4.0, 3.0}, {6.0, 5.0}},
    {{1.0, 2.0}, {3.0, 4.0}}
};
static const double expect[2] = {2.0, -2.0};

double skynet_linalg_det3(const double m[3][3]) {
    return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
         - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
         + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]);
}

double skynet_linalg_det(const double *m, size_t n) {
    if (n == 3) return skynet_linalg_det3((const double(*)[3])m);
    if (n == 2) return m[0]*m[3]-m[1]*m[2];
    if (n == 1) return m[0];
    return 0.0;
}
#include <skynet/linalg.h>

double skynet_linalg_det2(const double m[2][2]) {
    return m[0][0]*m[1][1] - m[0][1]*m[1][0];
}

double det(double *m, int n) {
	if (n == 2) return det2x2((double(*)[2])m);
	return 0.0; /* stub for larger */
}

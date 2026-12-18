#include <math.h>

double skynet_dot(const double *a, const double *b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double skynet_norm(const double *v, int n) {
    return sqrt(skynet_dot(v, v, n));
}

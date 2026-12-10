#include <math.h>

double skynet_vec_dot(const double *a, const double *b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double skynet_vec_norm(const double *v, int n) {
    return sqrt(skynet_vec_dot(v, v, n));
}

/* test vectors */
int skynet_vec_test(void) {
    double a[2] = {3.0, 4.0};
    double b[2] = {1.0, 0.0};
    return (skynet_vec_dot(a, b, 2) == 3.0) && (skynet_vec_norm(a, 2) == 5.0);
}
double skynet_vec_dot(const double *a, const double *b, unsigned n) {
    double s = 0.0;
    for (unsigned i = 0; i < n; ++i)
        s += a[i] * b[i];
    return s;
}

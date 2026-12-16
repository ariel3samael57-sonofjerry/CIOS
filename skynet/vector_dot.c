#include <stddef.h>

double skynet_vector_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

int skynet_vector_dot_test(void) {
    double a[] = {1.0, 2.0, 3.0};
    double b[] = {4.0, 5.0, 6.0};
    return skynet_vector_dot(a, b, 3) == 32.0;
}

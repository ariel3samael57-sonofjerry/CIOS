#include <stddef.h>

double seal_vec_norm(const double *v, size_t n, size_t dim) {
    if (n != dim) return -1.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        s += v[i] * v[i];
    }
    return s; /* sqrt omitted per minimal */
}

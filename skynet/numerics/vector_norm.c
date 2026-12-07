#include <stddef.h>

double skynet_vector_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        s += v[i] * v[i];
    }
    return s; /* sqrt omitted per minimal freestanding */
}

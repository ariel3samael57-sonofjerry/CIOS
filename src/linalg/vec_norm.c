#include <stdint.h>

double cios_vec_norm(const double *v, uint32_t n) {
    double s = 0.0;
    for (uint32_t i = 0; i < n; i++) s += v[i] * v[i];
    return s; /* sqrt omitted per freestanding minimal */
}

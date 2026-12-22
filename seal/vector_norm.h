#ifndef SEAL_VECTOR_NORM_H
#define SEAL_VECTOR_NORM_H
#include <stddef.h>
static inline double seal_vec_norm_l2(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
static inline double seal_vec_norm_l1(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] < 0 ? -v[i] : v[i];
    return s;
}
#endif

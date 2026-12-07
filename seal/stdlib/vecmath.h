#ifndef SEAL_STDLIB_VECMATH_H
#define SEAL_STDLIB_VECMATH_H

static inline void seal_vec_add_f32(float *restrict dst, const float *restrict a, const float *restrict b, unsigned n) {
    for (unsigned i = 0; i < n; i++) dst[i] = a[i] + b[i];
}

static inline void seal_vec_mul_f32(float *restrict dst, const float *restrict a, const float *restrict b, unsigned n) {
    for (unsigned i = 0; i < n; i++) dst[i] = a[i] * b[i];
}

#endif

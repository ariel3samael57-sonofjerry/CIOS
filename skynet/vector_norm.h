/* Freestanding C11 vector norm functions for Skynet numerics */
#ifndef SKYNET_VECTOR_NORM_H
#define SKYNET_VECTOR_NORM_H

typedef unsigned long size_t;

static inline double skynet_vec_norm_l1(const double *v, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double val = v[i];
        if (val < 0.0) {
            val = -val;
        }
        sum += val;
    }
    return sum;
}

static inline double skynet_vec_norm_linf(const double *v, size_t n) {
    double max_val = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double val = v[i];
        if (val < 0.0) {
            val = -val;
        }
        if (val > max_val) {
            max_val = val;
        }
    }
    return max_val;
}

static inline double skynet_vec_norm_l2_sq(const double *v, size_t n) {
    double sum_sq = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_sq += v[i] * v[i];
    }
    return sum_sq;
}

static inline double skynet_vec_norm_l2(const double *v, size_t n) {
    double sq = skynet_vec_norm_l2_sq(v, n);
    if (sq <= 0.0) return 0.0;
    double x = sq;
    /* Freestanding Newton-Raphson sqrt */
    for (int iter = 0; iter < 16; ++iter) {
        x = 0.5 * (x + sq / x);
    }
    return x;
}

#endif /* SKYNET_VECTOR_NORM_H */

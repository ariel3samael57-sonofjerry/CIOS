#include <stdint.h>

static double forward_step(const double *pi, const double *A, uint32_t n, uint32_t t) {
    double p = 0.0;
    for (uint32_t i = 0; i < n; i++) p += pi[i] * A[i * n + t];
    return p;
}

double regime_switch_prob(const double *pi, const double *A, uint32_t n) {
    if (n == 0) return 0.0;
    double p = forward_step(pi, A, n, 0);
    for (uint32_t t = 1; t < n; t++) p = forward_step(&p, A, 1, t);
    return p;
}

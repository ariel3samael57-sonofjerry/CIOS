#include <stdint.h>
void perturb_returns(double *r, size_t n, uint64_t seed) {
    for (size_t i = 0; i < n; i++) {
        seed = seed * 6364136223846793005ULL + 1;
        double p = (seed >> 32) * (1.0 / 4294967296.0) - 0.5;
        r[i] *= (1.0 + p * 0.01);
    }
}

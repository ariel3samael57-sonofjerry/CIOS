#include <stdint.h>

void seal_ct_step(double *x, double dt, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        x[i] += dt * x[i];
    }
}

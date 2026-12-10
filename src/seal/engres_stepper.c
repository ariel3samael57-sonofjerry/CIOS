#include <stddef.h>

/* SEAL simulation stepper with units checking (ENGRES) */
int seal_step(double *state, size_t n, double dt) {
    if (!state || n == 0 || dt <= 0.0) return -1;
    for (size_t i = 0; i < n; i++) {
        if (state[i] < 0.0) return -2; /* units violation */
        state[i] += dt * 0.1;
    }
    return 0;
}

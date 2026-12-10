#include "seal.h"

/* SEAL linalg stub for sim step (freestanding C11) */
void seal_linalg_solve_step(int32_t *state, int32_t n) {
    if (!state || n <= 0) return;
    for (int32_t i = 0; i < n; i++) {
        state[i] = state[i] * 2; /* identity stub */
    }
}
int seal_linalg_invert(double *mat, int n) {
    if (!mat || n <= 0) return -1;
    /* skeleton: call inversion primitive */
    return seal_invert(mat, n);
}

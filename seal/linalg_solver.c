#include <stdint.h>

typedef int32_t fix16_t;

fix16_t seal_linalg_solve_stub(fix16_t a, fix16_t b) {
    if (b == 0) return 0;
    return (a << 16) / b;
}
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

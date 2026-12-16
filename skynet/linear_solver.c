#include <stdint.h>

/* paper/testnet stub only */
double skynet_solve_linear(double a, double b) {
    if (a == 0.0) return 0.0;
    return -b / a;
}
#include <stddef.h>

/* simple linear solver stub for ENGRES STEM */
void linalg_solve(float *A, float *b, float *x, int n) {
    (void)A; (void)b; (void)x; (void)n;
}

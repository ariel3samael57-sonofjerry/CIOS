/* Linear algebra solver example for circuit analysis.
 * Freestanding C11 implementation, no libc dependencies.
 * Demonstrates solving a system Ax = b using Gaussian elimination.
 * The example solves a simple resistive network:
 *   V1 - R1 - V2 - R2 - GND
 *   with a voltage source V1 = 10V, R1 = 1kΩ, R2 = 2kΩ.
 * The node voltage V2 is found by solving:
 *   (1/R1 + 1/R2) * V2 = V1 / R1
 * which translates to a 1x1 linear system.
 */

/* Minimal types for freestanding environment */
typedef unsigned long size_t;
typedef double real_t;

/* Solve n×n linear system A·x = b using naive Gaussian elimination.
 * A is a pointer to n*n matrix stored row‑major.
 * b is a pointer to right‑hand side vector.
 * x is output vector (may alias b).
 * Returns 0 on success, non‑zero on singular matrix.
 */
static int solve_linear_system(const real_t *A, const real_t *b,
                               real_t *x, size_t n)
{
    /* Copy A and b into mutable local buffers */
    real_t aug[64];          /* support up to 8×8 systems (8*8+8) */
    if (n == 0 || n > 8) return -1;
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < n; ++j) {
            aug[i * (n + 1) + j] = A[i * n + j];
        }
        aug[i * (n + 1) + n] = b[i];
    }

    /* Forward elimination */
    for (size_t col = 0; col < n; ++col) {
        /* Find pivot */
        size_t pivot = col;
        for (size_t row = col + 1; row < n; ++row) {
            if ( (aug[row * (n + 1) + col] > aug[pivot * (n + 1) + col] ?
                  aug[row * (n + 1) + col] : -aug[row * (n + 1) + col]) >
                 (aug[pivot * (n + 1) + col] > aug[pivot * (n + 1) + col] ?
                  aug[pivot * (n + 1) + col] : -aug[pivot * (n + 1) + col]) )
                )
                pivot = row;
        }
        if (aug[pivot * (n + 1) + col] == 0.0) return -2; /* singular */
        /* Swap rows if needed */
        if (pivot != col) {
            for (size_t k = col; k <= n; ++k) {
                real_t tmp = aug[col * (n + 1) + k];
                aug[col * (n + 1) + k] = aug[pivot * (n + 1) + k];
                aug[pivot * (n + 1) + k] = tmp;
            }
        }
        /* Eliminate below */
        for (size_t row = col + 1; row < n; ++row) {
            real_t factor = aug[row * (n + 1) + col] / aug[col * (n + 1) + col];
            for (size_t k = col; k <= n; ++k) {
                aug[row * (n + 1) + k] -= factor * aug[col * (n + 1) + k];
            }
        }
    }

    /* Back substitution */
    for (size_t i = n; i-- > 0;) {
        real_t sum = aug[i * (n + 1) + n];
        for (size_t j = i + 1; j < n; ++j) {
            sum -= aug[i * (n + 1) + j] * x[j];
        }
        x[i] = sum / aug[i * (n + 1) + i];
    }
    return 0;
}

/* Example entry point for the Skynet test harness */
void skynet_linear_solver_example(void)
{
    /* 1×1 system for node voltage V2 */
    const real_t A[1] = { 1.0/1000.0 + 1.0/2000.0 };   /* conductance sum */
    const real_t b[1] = { 10.0 / 1000.0 };           /* source current */
    real_t x[1];
    int rc = solve_linear_system(A, b, x, 1);
    /* In a real Skynet environment, store result in a known location */
    volatile real_t result = (rc == 0) ? x[0] : -1.0;
    (void)result; /* suppress unused warning */
}

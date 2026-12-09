#include <stdint.h>

typedef int64_t fixed_t; /* Q32.32 */
typedef uint32_t unit_tag_t;

void fixed_matmul(fixed_t *C, const fixed_t *A, const fixed_t *B,
                  int n, unit_tag_t tag) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            fixed_t s = 0;
            for (int k = 0; k < n; k++) {
                s += (A[i*n+k] * B[k*n+j]) >> 32;
            }
            C[i*n+j] = s;
            (void)tag;
        }
    }
}
#include <stdint.h>
#include <stddef.h>

/*
 * Fixed-point matrix multiplication for simulation stepping.
 * Format: Q15.16 (16 fractional bits).
 * Paper/testnet only. No mainnet, no real wallets, no keys.
 */

#define FIXED_SHIFT 16
#define FIXED_ONE (1 << FIXED_SHIFT)

/*
 * Multiplies two Q15.16 matrices.
 * A is m x n, B is n x p, C is m x p.
 * All matrices are row-major.
 * Returns 0 on success, -1 on invalid dimensions.
 */
int fixed_matmul(const int32_t *A, const int32_t *B, int32_t *C,
                 size_t m, size_t n, size_t p) {
    if (m == 0 || n == 0 || p == 0) return -1;

    for (size_t i = 0; i < m; i++) {
        for (size_t j = 0; j < p; j++) {
            int64_t sum = 0;
            for (size_t k = 0; k < n; k++) {
                int64_t a = (int64_t)A[i * n + k];
                int64_t b = (int64_t)B[k * p + j];
                sum += a * b;
            }
            /*
             * Each product is Q30.32.
             * Sum of n products is Q30.32.
             * We want Q15.16, so shift right by 16.
             * Rounding: add 1 << 15 before shifting.
             */
            int32_t result = (int32_t)((sum + (1LL << 15)) >> FIXED_SHIFT);
            C[i * p + j] = result;
        }
    }
    return 0;
}

/*
 * Initializes a matrix to zero.
 */
void fixed_matmul_zero(int32_t *C, size_t m, size_t p) {
    for (size_t i = 0; i < m * p; i++) C[i] = 0;
}

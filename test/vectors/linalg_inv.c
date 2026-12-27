/* Test vectors for matrix inversion (linalg feature).
 * Paper/testnet only. No mainnet, no real wallets, no keys.
 *
 * These vectors define expected outputs for 2x2 and 3x3 invertible matrices.
 * The test harness (not shown) will:
 *   1. Call the inversion routine on each input matrix.
 *   2. Compare result against expected with tolerance 1e-9.
 *   3. Fail if any vector mismatches.
 *
 * Without the inversion implementation, all vectors fail (expected).
 */

#include <stdint.h>

typedef struct {
    int32_t n;
    const double *in;
    const double *expected;
} inv_vector_t;

static const double in_2x2[] = { 4.0, 7.0, 2.0, 6.0 };
static const double exp_2x2[] = { 0.6, -0.7, -0.2, 0.4 };

static const inv_vector_t vectors[] = {
    { 2, in_2x2, exp_2x2 },
};

const inv_vector_t *linalg_inv_vectors(size_t *count) {
    *count = sizeof(vectors) / sizeof(vectors[0]);
    return vectors;
}

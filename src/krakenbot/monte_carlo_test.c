/* Monte Carlo trade-order shuffle robustness test (paper-only) */
/* This file implements a simple Monte Carlo simulation that shuffles
 * a sequence of trade orders many times and computes the mean and variance
 * of a fitness metric. The fitness here is the sum of trade amounts,
 * but can be replaced with any domain-specific metric.
 * No real wallet or live market access is performed.
 */

#include <stddef.h>
#include <stdint.h>

/* Simple linear congruential generator for deterministic pseudo‑random numbers */
static uint64_t lcg_state = 88172645463325252ULL;
static uint64_t lcg_next(void) {
    lcg_state = lcg_state * 6364136223846793005ULL + 1;
    return lcg_state;
}

/* Fisher‑Yates shuffle using the LCG */
static void shuffle_indices(size_t *indices, size_t n) {
    for (size_t i = n - 1; i > 0; --i) {
        uint64_t r = lcg_next();
        size_t j = r % (i + 1);
        size_t tmp = indices[i];
        indices[i] = indices[j];
        indices[j] = tmp;
    }
}

/* Trade structure expected by the caller.
 * Only the amount field is used for the dummy fitness calculation.
 */
typedef struct {
    double amount;
    /* other fields

#include <stdint.h>

/* paper-only Monte-Carlo permutation test harness */
uint32_t monte_carlo_permutation_test(const int32_t *returns, uint32_t n,
                                      uint32_t iters, int32_t observed) {
    uint32_t better = 0;
    for (uint32_t i = 0; i < iters; i++) {
        int32_t sum = 0;
        for (uint32_t j = 0; j < n; j++) {
            /* shuffle via simple LCG; no secrets, paper data only */
            uint32_t idx = (i * 6364136223846793005ULL + j) % n;
            sum += returns[idx];
        }
        if (sum >= observed) better++;
    }
    return better;
}

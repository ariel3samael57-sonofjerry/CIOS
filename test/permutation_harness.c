#include <stdint.h>
#include <stddef.h>

uint64_t monte_carlo_permutation(uint64_t *returns, size_t n, size_t iters) {
    uint64_t sum = 0;
    for (size_t i = 0; i < iters; i++) {
        uint64_t s = 0;
        for (size_t j = 0; j < n; j++) {
            size_t k = (j + i) % n;
            s += returns[k];
        }
        if (s > sum) sum = s;
    }
    return sum;
}

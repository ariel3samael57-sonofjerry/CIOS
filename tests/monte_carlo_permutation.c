#include <stdint.h>
#include <stddef.h>

uint64_t monte_carlo_permutation_test(const uint64_t *samples, size_t n, size_t iters) {
    uint64_t stat = 0;
    for (size_t i = 0; i < iters; i++) {
        uint64_t s = 0;
        for (size_t j = 0; j < n; j++) s += samples[j] ^ (i + j);
        if (s > stat) stat = s;
    }
    return stat;
}

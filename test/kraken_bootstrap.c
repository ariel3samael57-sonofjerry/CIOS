#include <stdint.h>

static uint64_t kraken_bootstrap(uint64_t *samples, size_t n, size_t B) {
    uint64_t sum = 0;
    for (size_t b = 0; b < B; b++) {
        uint64_t res = 0;
        for (size_t i = 0; i < n; i++) {
            size_t j = (size_t)((samples[i] * 6364136223846793005ULL + 1) % n);
            res += samples[j];
        }
        sum += res / n;
    }
    return sum / B;
}

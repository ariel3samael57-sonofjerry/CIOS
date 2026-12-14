#include <stdint.h>

void gen_vesting_vectors(uint64_t *out, size_t n) {
    for (size_t i = 0; i < n; i++) {
        out[i] = (i * 1000ULL) + (i % 7);
    }
}

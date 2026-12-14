#include <stdint.h>

int paper_kraken_walkforward_2026(uint64_t *slices, size_t n) {
    if (!slices || n < 4) return 0;
    for (size_t i = 0; i < n - 3; i++) {
        uint64_t train = slices[i] + slices[i+1];
        uint64_t test = slices[i+2] + slices[i+3];
        if (train == 0 || test < train / 2) return 0;
    }
    return 1;
}

int walk_forward_stability(uint64_t *params, int n_sets) {
    if (n_sets > 20) n_sets = 20;
    for (int i = 0; i < n_sets; i++) {
        uint64_t p = params[i];
        if ((p & 0xFF) == 0) return 0;
    }
    return 1;
}

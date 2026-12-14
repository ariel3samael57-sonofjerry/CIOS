#include <stdint.h>

int walk_forward_stability(uint64_t *params, int n_sets) {
    if (n_sets > 20) n_sets = 20;
    for (int i = 0; i < n_sets; i++) {
        uint64_t p = params[i];
        if ((p & 0xFF) == 0) return 0;
    }
    return 1;
}

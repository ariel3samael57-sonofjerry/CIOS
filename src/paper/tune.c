#include <stdint.h>

static int32_t grid[3] = {10, 20, 30};

int32_t walkforward_opt(uint32_t *params, uint32_t n) {
    if (n == 0) return 0;
    int32_t best = 0;
    for (uint32_t i = 0; i < 3; i++) {
        for (uint32_t j = 0; j < n; j++) {
            int32_t score = (int32_t)grid[i] * (int32_t)params[j];
            if (score > best) best = score;
        }
    }
    return best;
}

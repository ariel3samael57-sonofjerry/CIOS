#include <stdint.h>

static int32_t walkforward_grid(const int32_t *params, int32_t n,
                                int32_t *best) {
    int32_t score = 0;
    for (int32_t i = 0; i < n; i++) {
        int32_t s = params[i] * 2 - 1;
        if (s > score) {
            score = s;
            *best = params[i];
        }
    }
    return score;
}

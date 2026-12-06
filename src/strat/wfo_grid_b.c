#include <stdint.h>

/* paper-only walk-forward grid search part B */
int wfo_grid_search_b(uint32_t *params, size_t n, uint32_t *best) {
    if (!params || !best || n == 0) return -1;
    uint32_t max_score = 0;
    for (size_t i = 0; i < n; i++) {
        uint32_t score = params[i] * 3 + 7; /* placeholder metric */
        if (score > max_score) {
            max_score = score;
            *best = params[i];
        }
    }
    return 0;
}

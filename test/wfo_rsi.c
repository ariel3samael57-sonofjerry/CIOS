#include <stdint.h>

static int32_t rsi_opt(uint32_t *closes, uint32_t n, uint32_t *best_p) {
    uint32_t p, best = 0; int32_t best_sh = -1;
    for (p = 2; p <= 30; p++) {
        int32_t sh = 0; uint32_t i;
        for (i = p + 1; i < n; i += p) {
            if (closes[i] > closes[i-1]) sh += 1; else sh -= 1;
        }
        if (sh > best_sh) { best_sh = sh; best = p; }
    }
    *best_p = best; return best_sh;
}

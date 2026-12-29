#include <stdint.h>

/* paper-only: max consecutive losses in equity curve */
uint32_t max_consecutive_losses(const int32_t *pnl, size_t n) {
    uint32_t max = 0, cur = 0;
    for (size_t i = 0; i < n; ++i) {
        if (pnl[i] < 0) {
            if (++cur > max) max = cur;
        } else {
            cur = 0;
        }
    }
    return max;
}

#include <stdint.h>

int ema_alignment_filter(uint32_t ema_fast, uint32_t ema_mid, uint32_t ema_slow) {
    if (ema_fast > ema_mid && ema_mid > ema_slow) {
        return 1;
    }
    return 0;
}
#include <stdint.h>
int ema_aligned(const int32_t *emas, int n) {
    if (n < 2) return 0;
    for (int i = 1; i < n; ++i) if (emas[i-1] <= emas[i]) return 0;
    return 1;
}

/* paper-only Donchian breakout (no mainnet, no keys) */
#include <stdint.h>

int donchian_breakout(const int32_t *high, const int32_t *low,
                      const int32_t *close, int len, int period) {
    if (len < period + 1) return 0;
    int32_t ch_high = high[len-period-1];
    int32_t ch_low = low[len-period-1];
    for (int i = len-period; i < len-1; i++) {
        if (high[i] > ch_high) ch_high = high[i];
        if (low[i] < ch_low) ch_low = low[i];
    }
    if (close[len-1] > ch_high) return 1;
    if (close[len-1] < ch_low) return -1;
    return 0;
}

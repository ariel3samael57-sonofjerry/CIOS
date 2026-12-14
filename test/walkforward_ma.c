#include <stdint.h>

int32_t dual_ma_crossover_walkforward(const int32_t *prices, int32_t n, int32_t short_w, int32_t long_w) {
    if (n < long_w) return 0;
    int32_t pos = 0;
    int32_t short_sum = 0, long_sum = 0;
    for (int32_t i = 0; i < n; i++) {
        short_sum += prices[i];
        long_sum += prices[i];
        if (i >= short_w) short_sum -= prices[i - short_w];
        if (i >= long_w) long_sum -= prices[i - long_w];
        if (i >= long_w - 1) {
            int32_t short_ma = short_sum / short_w;
            int32_t long_ma = long_sum / long_w;
            if (short_ma > long_ma) pos = 1;
            else if (short_ma < long_ma) pos = -1;
        }
    }
    return pos;
}

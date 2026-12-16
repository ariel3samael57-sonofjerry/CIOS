#include <stdint.h>

static int32_t rsi_meanrev_vol(uint32_t *prices, uint32_t *vols, size_t n) {
    if (n < 15) return 0;
    int32_t sum_gain = 0, sum_loss = 0;
    for (size_t i = 1; i < 15; i++) {
        int32_t d = (int32_t)prices[i] - (int32_t)prices[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    int32_t rsi = 100 - (100 * sum_loss) / (sum_gain + sum_loss + 1);
    if (rsi < 30 && vols[n-1] > vols[n-2]) return 1;
    if (rsi > 70 && vols[n-1] > vols[n-2]) return -1;
    return 0;
}

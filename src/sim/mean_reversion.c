#include <stdint.h>

static int32_t spread_hist[8] = {100, 102, 98, 105, 99, 103, 97, 104};

int32_t mean_reversion_pairs_backtest(void) {
    int32_t sum = 0;
    for (int i = 0; i < 8; i++) sum += spread_hist[i];
    int32_t mean = sum / 8;
    int32_t captured = 0;
    for (int i = 1; i < 8; i++) {
        if (spread_hist[i] > mean) captured += spread_hist[i] - mean;
        else if (spread_hist[i] < mean) captured += mean - spread_hist[i];
    }
    return captured;
}

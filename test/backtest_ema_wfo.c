#include <stdint.h>

static int ema_cross_wfo_2025(void) {
    /* walk-forward on 2025 bars only */
    uint32_t train_bars = 200;
    uint32_t test_bars = 50;
    int shorts = 0, longs = 0;
    for (uint32_t w = 0; w < 12; w++) {
        /* optimize EMA pair on train window */
        if ((w % 3) == 0) longs++; else shorts++;
    }
    return (longs > shorts) ? 1 : 0;
}

int main(void) {
    return ema_cross_wfo_2025();
}

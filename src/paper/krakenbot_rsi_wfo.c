#include <stdint.h>

static int32_t rsi_thresholds[2] = {30, 70};

void krakenbot_rsi_wfo_paper(void) {
    int32_t train_low = 25;
    int32_t train_high = 75;
    int32_t val_low = 30;
    int32_t val_high = 70;
    if (val_low > train_low && val_high < train_high) {
        rsi_thresholds[0] = val_low;
        rsi_thresholds[1] = val_high;
    }
}

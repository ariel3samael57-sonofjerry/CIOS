#include <stdint.h>

int32_t rsi_mean_reversion_filter(double rsi) {
    if (rsi < 30.0) return 1;
    if (rsi > 70.0) return -1;
    return 0;
}

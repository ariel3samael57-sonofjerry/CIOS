#include <stdint.h>

int32_t pivot_breakout(double close, double pivot) {
    if (close > pivot) return 1;
    if (close < pivot) return -1;
    return 0;
}

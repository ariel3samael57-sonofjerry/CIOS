#include <stdint.h>

/* paper-only pivot reversal filter */
int32_t pivot_reversal_filter(int32_t high, int32_t low, int32_t close, int32_t prev_pivot) {
    int32_t pivot = (high + low + close) / 3;
    if (prev_pivot == 0) return pivot;
    if ((pivot > prev_pivot) && (close < pivot)) return -1; /* bearish reversal */
    if ((pivot < prev_pivot) && (close > pivot)) return 1;  /* bullish reversal */
    return 0;
}

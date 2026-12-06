#include <stdint.h>

int rsi_divergence_filter(int64_t price[], int64_t rsi[], size_t n) {
    if (n < 3) return 0;
    int bull_div = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    int bear_div = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    if (bull_div || bear_div) return 1;
    return 0;
}

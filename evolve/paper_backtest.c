#include <stdbool.h>

static bool rsi_divergence_filter(double price[], double rsi[], size_t n) {
    if (n < 3) return false;
    bool bull_div = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear_div = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull_div || bear_div;
}

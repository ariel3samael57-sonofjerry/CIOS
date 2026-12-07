#include <stdbool.h>

/* paper-only RSI divergence detector for strategy evolve */
bool rsi_divergence_detect(const double *price, const double *rsi, int len) {
    if (len < 3) return false;
    bool bull_div = (price[len-1] < price[len-2]) && (rsi[len-1] > rsi[len-2]);
    bool bear_div = (price[len-1] > price[len-2]) && (rsi[len-1] < rsi[len-2]);
    return bull_div || bear_div;
}

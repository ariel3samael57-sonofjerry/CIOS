#include <stdbool.h>

bool detect_rsi_divergence(const double *price, const double *rsi, int len) {
    if (len < 2) return false;
    bool price_up = price[len-1] > price[len-2];
    bool rsi_down = rsi[len-1] < rsi[len-2];
    return price_up && rsi_down;
}

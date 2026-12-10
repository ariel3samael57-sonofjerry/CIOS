#include <stdbool.h>

bool rsi_hidden_divergence(const double *price, const double *rsi, int len) {
    if (len < 3) return false;
    bool price_hl = price[len-1] > price[len-3] && price[len-2] > price[len-3];
    bool rsi_ll = rsi[len-1] < rsi[len-3] && rsi[len-2] < rsi[len-3];
    bool price_lh = price[len-1] < price[len-3] && price[len-2] < price[len-3];
    bool rsi_hl = rsi[len-1] > rsi[len-3] && rsi[len-2] > rsi[len-3];
    return (price_hl && rsi_ll) || (price_lh && rsi_hl);
}

#include <stdbool.h>
#include <stddef.h>

bool rsi_divergence_scan(const double *prices, const double *rsi, size_t len) {
    if (len < 2) return false;
    if (prices[len-1] > prices[len-2] && rsi[len-1] < rsi[len-2]) return true;
    if (prices[len-1] < prices[len-2] && rsi[len-1] > rsi[len-2]) return true;
    return false;
}

#include <stdbool.h>
#include <stddef.h>

bool rsi_divergence(const double *prices, const double *rsi, size_t n) {
    if (n < 3) return false;
    bool bull = (prices[n-1] < prices[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear = (prices[n-1] > prices[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull || bear;
}

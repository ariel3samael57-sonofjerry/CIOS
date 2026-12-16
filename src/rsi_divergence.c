#include <stddef.h>

int rsi_divergence_scan(const double *price, const double *rsi, size_t n) {
    if (n < 3) return 0;
    for (size_t i = 2; i < n; ++i) {
        if (price[i] > price[i-1] && price[i-1] > price[i-2] &&
            rsi[i] < rsi[i-1] && rsi[i-1] < rsi[i-2]) return 1;
        if (price[i] < price[i-1] && price[i-1] < price[i-2] &&
            rsi[i] > rsi[i-1] && rsi[i-1] > rsi[i-2]) return -1;
    }
    return 0;
}
#include <stdbool.h>
#include <stddef.h>
static inline int rsi_divergence(const double *price, const double *rsi, size_t n) {
    if (n < 3) return 0;
    int bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    int bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}


bool rsi_divergence(const double *prices, const double *rsi, size_t n) {
    if (n < 3) return false;
    bool bull = (prices[n-1] < prices[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear = (prices[n-1] > prices[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull || bear;
}

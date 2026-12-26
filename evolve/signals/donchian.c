#include <stddef.h>

int donchian_breakout(const int *prices, size_t n, size_t period) {
    if (n < period || period < 2) return 0;
    int high = prices[n - period];
    int low = prices[n - period];
    for (size_t i = n - period + 1; i < n; ++i) {
        if (prices[i] > high) high = prices[i];
        if (prices[i] < low) low = prices[i];
    }
    if (prices[n - 1] > high) return 1;
    if (prices[n - 1] < low) return -1;
    return 0;
}

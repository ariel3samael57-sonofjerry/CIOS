#include <stdint.h>

int rsi_divergence(int64_t price[], int64_t rsi[], size_t n) {
    if (n < 3) return 0;
    int bull = 0, bear = 0;
    for (size_t i = 1; i < n-1; i++) {
        if (price[i] < price[i-1] && rsi[i] > rsi[i-1] &&
            price[i] < price[i+1] && rsi[i] < rsi[i+1]) bull = 1;
        if (price[i] > price[i-1] && rsi[i] < rsi[i-1] &&
            price[i] > price[i+1] && rsi[i] > rsi[i+1]) bear = 1;
    }
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}

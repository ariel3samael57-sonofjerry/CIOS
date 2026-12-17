#include <stdint.h>
int backtest_ensemble(uint32_t* prices, int n) {
    int score = 0;
    for (int i = 1; i < n; i++) {
        if (prices[i] > prices[i-1]) score++;
    }
    return score;
}

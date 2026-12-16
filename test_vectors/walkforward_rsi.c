#include <stdint.h>

int rsi_walkforward_robustness(uint32_t *prices, int n, int step) {
    int pass = 0;
    for (int w = 0; w < n - step; w += step) {
        int above = 0, below = 0;
        for (int i = w; i < w + step - 1; i++) {
            int delta = prices[i+1] - prices[i];
            if (delta > 0) above++; else if (delta < 0) below++;
        }
        if (above > below) pass++;
    }
    return pass;
}

#include <stdint.h>

int backtest_basket(const int32_t *prices, int n_sym, int n_steps, int32_t *pnl) {
    if (!prices || n_sym <= 0 || n_steps <= 0 || !pnl) return -1;
    int32_t sum = 0;
    for (int t = 0; t < n_steps; t++) {
        int32_t basket = 0;
        for (int s = 0; s < n_sym; s++) {
            basket += prices[t * n_sym + s];
        }
        sum += basket / n_sym;
    }
    *pnl = sum;
    return 0;
}

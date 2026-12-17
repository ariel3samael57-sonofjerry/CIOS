#include <stdint.h>

static int32_t rsi_divergence_backtest(const int32_t *price, const int32_t *rsi, size_t n) {
    int32_t trades = 0;
    for (size_t i = 2; i < n; ++i) {
        if (price[i] > price[i-1] && rsi[i] < rsi[i-1]) {
            trades++;
        } else if (price[i] < price[i-1] && rsi[i] > rsi[i-1]) {
            trades++;
        }
    }
    return trades;
}

int main(void) {
    static const int32_t price[8] = {100,101,102,101,100,99,98,99};
    static const int32_t rsi[8] = {50,55,60,58,45,40,35,42};
    int32_t res = rsi_divergence_backtest(price, rsi, 8);
    (void)res;
    return 0;
}

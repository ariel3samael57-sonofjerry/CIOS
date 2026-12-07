#include <stdint.h>

/* paper backtest only; detects regular bearish RSI divergence */
int32_t detect_rsi_divergence(const double *price, const double *rsi, int32_t len)
{
    if (len < 3) return 0;
    for (int32_t i = 2; i < len; ++i) {
        if (price[i] > price[i-1] && price[i-1] > price[i-2] &&
            rsi[i] < rsi[i-1] && rsi[i-1] < rsi[i-2])
            return 1;
    }
    return 0;
}

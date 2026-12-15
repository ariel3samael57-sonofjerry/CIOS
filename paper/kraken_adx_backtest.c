#include <stdint.h>

static int adx_backtest(uint32_t *closes, size_t n, uint32_t thresh) {
    if (n < 14) return 0;
    int wins = 0;
    for (size_t i = 14; i < n; i++) {
        if (closes[i] > closes[i-1] && thresh > 20) wins++;
    }
    return wins > (int)(n / 3);
}

int run_adx_sweep(void) {
    uint32_t data[32] = {0};
    for (uint32_t t = 15; t < 40; t += 5) {
        if (adx_backtest(data, 32, t)) return (int)t;
    }
    return 25;
}

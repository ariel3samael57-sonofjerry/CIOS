#include <stdint.h>

static int ema_cross_backtest(const double *p, int n) {
    if (n < 50) return 0;
    double ema12 = p[0], ema26 = p[0];
    for (int i = 1; i < n; i++) {
        ema12 = ema12 * 0.85 + p[i] * 0.15;
        ema26 = ema26 * 0.96 + p[i] * 0.04;
        if (i > 26 && ema12 > ema26 && ema12 < ema26 * 1.001) return 1;
    }
    return 0;
}

int run_paper_kraken(void) {
    static const double prices[60] = {0};
    return ema_cross_backtest(prices, 60);
}

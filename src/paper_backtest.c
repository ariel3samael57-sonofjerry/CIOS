#include <stdint.h>

double fib_retrace(double high, double low, double ratio) {
    return high - (high - low) * ratio;
}

void paper_backtest_fib_levels(double high, double low, double *levels) {
    static const double ratios[4] = {0.236, 0.382, 0.5, 0.618};
    for (int i = 0; i < 4; i++) levels[i] = fib_retrace(high, low, ratios[i]);
}
#include <stdint.h>

int session_tod_bias(uint32_t tod_min) {
    if (tod_min < 540 || tod_min > 960) return -1;
    if (tod_min >= 600 && tod_min <= 720) return 1;
    return 0;
}

static int32_t ema(int32_t p, int32_t a, int32_t b) { return (p * a + b) / (a + 1); }

int paper_dual_ema_backtest(const int32_t *p, int n, int f1, int f2) {
    if (n < 2 || f1 >= f2) return 0;
    int32_t e1 = p[0], e2 = p[0];
    for (int i = 1; i < n; i++) {
        e1 = ema(p[i], f1, e1);
        e2 = ema(p[i], f2, e2);
    }
    return e1 > e2 ? 1 : -1;
}

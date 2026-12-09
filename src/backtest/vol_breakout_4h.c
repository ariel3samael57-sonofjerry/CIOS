#include <stdint.h>

int backtest_vol_breakout_4h(const double *closes, const double *highs, const double *lows, size_t n, double atr_mult, int session_start, int session_end) {
    if (n < 20) return 0;
    double atr = 0.0;
    for (size_t i = 1; i < 20; ++i) {
        double tr = highs[i] - lows[i];
        if (tr > atr) atr = tr;
    }
    for (size_t i = 20; i < n; ++i) {
        int hour = (i % 6);
        if (hour < session_start || hour > session_end) continue;
        if (highs[i] > closes[i-1] + atr * atr_mult) return 1;
    }
    return 0;
}

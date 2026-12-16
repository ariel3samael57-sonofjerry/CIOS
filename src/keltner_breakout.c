#include <stdint.h>

int keltner_breakout(const double *close, const double *high, const double *low, int n, double mult, int *signal) {
    if (n < 2) return 0;
    double ema = close[0];
    double atr = high[0] - low[0];
    for (int i = 1; i < n; i++) {
        ema = ema * 0.9 + close[i] * 0.1;
        double tr = high[i] - low[i];
        atr = atr * 0.9 + tr * 0.1;
    }
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (close[n-1] > upper) { *signal = 1; return 1; }
    if (close[n-1] < lower) { *signal = -1; return 1; }
    *signal = 0;
    return 1;
}

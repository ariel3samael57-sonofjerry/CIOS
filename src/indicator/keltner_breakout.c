#include <stdint.h>

int keltner_breakout_signal(const double *close, const double *high,
                            const double *low, size_t n, double ema,
                            double atr, double mult) {
    if (n < 2) return 0;
    double upper = ema + mult * atr;
    double lower = ema - mult * atr;
    if (close[n-1] > upper && close[n-2] <= upper) return 1;
    if (close[n-1] < lower && close[n-2] >= lower) return -1;
    return 0;
}

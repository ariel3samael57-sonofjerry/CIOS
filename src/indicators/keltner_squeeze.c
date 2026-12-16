#include <stdbool.h>

bool keltner_squeeze(const double *atr, const double *ema, int n, double mult) {
    if (n < 2) return false;
    double width = 0.0;
    for (int i = 0; i < n; i++) {
        double upper = ema[i] + atr[i] * mult;
        double lower = ema[i] - atr[i] * mult;
        width += upper - lower;
    }
    double avg = width / n;
    double last = (ema[n-1] + atr[n-1]*mult) - (ema[n-1] - atr[n-1]*mult);
    return last < (avg * 0.5);
}

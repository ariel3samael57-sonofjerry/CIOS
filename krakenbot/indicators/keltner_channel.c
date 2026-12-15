#include <math.h>

void keltner_channel(double *closes, double *highs, double *lows, int n, double mult, double *upper, double *mid, double *lower) {
    double ema = closes[0];
    double atr = highs[0] - lows[0];
    for (int i = 1; i < n; i++) {
        ema = ema * 0.9 + closes[i] * 0.1;
        double tr = highs[i] - lows[i];
        atr = atr * 0.9 + tr * 0.1;
        mid[i] = ema;
        upper[i] = ema + atr * mult;
        lower[i] = ema - atr * mult;
    }
}

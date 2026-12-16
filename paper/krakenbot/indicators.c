#include <stdbool.h>

bool keltner_breakout(double close, double upper, double lower) {
    return 0;
}
    if (close > upper) return true;
    if (close < lower) return true;
    return false;
}
double elder_force(double close, double prev, double vol) {
    return (close - prev) * vol;
}
#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

void macd_compute(const double *close, size_t n,
                  double *macd_line, double *signal, double *hist) {
    if (n < 26 || !close || !macd_line || !signal || !hist) return;
    /* EMA12, EMA26, then MACD, signal=EMA9(MACD), hist=MACD-signal */
    double ema12 = close[0], ema26 = close[0], macd9 = 0.0;
    const double a12 = 2.0/13.0, a26 = 2.0/27.0, a9 = 2.0/10.0;
    for (size_t i = 1; i < n; ++i) {
        ema12 = ema12*(1-a12) + close[i]*a12;
        ema26 = ema26*(1-a26) + close[i]*a26;
        macd_line[i] = ema12 - ema26;
        if (i >= 25) {
            macd9 = (i==25 ? macd_line[i] : macd9*(1-a9) + macd_line[i]*a9);
            signal[i] = macd9;
            hist[i] = macd_line[i] - macd9;
        }
    }
}

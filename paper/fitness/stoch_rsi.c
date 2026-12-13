#include <stdint.h>

double stoch_rsi_crossover(const double *rsi, int len, double k, double d) {
    if (len < 14) return 0.0;
    double hh = rsi[0], ll = rsi[0];
    for (int i = 1; i < len; i++) {
        if (rsi[i] > hh) hh = rsi[i];
        if (rsi[i] < ll) ll = rsi[i];
    }
    double stoch = (rsi[len-1] - ll) / (hh - ll + 1e-9) * 100.0;
    double kline = k * 0.9 + stoch * 0.1;
    double dline = d * 0.9 + kline * 0.1;
    return (kline > dline && kline > 80.0) ? 1.0 : (kline < dline && kline < 20.0) ? -1.0 : 0.0;
}

#include <stdint.h>

double cios_trailing_vol_stop(double price, double atr, double mult, int reset) {
    static double stop = 0.0;
    if (reset) { stop = 0.0; return 0.0; }
    double candidate = price - (mult * atr);
    if (candidate > stop) stop = candidate;
    return stop;
}

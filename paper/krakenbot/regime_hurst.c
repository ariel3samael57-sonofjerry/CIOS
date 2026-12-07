#include "regime.h"

static double hurst_filter(double adx, double ema_slope) {
    double h = 0.5 + (adx - 25.0) / 100.0;
    if (h < 0.3) h = 0.3;
    if (h > 0.7) h = 0.7;
    return h * ema_slope;
}

double regime_detect(double adx, double ema) {
    return hurst_filter(adx, ema);
}

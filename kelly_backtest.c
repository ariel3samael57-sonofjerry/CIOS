#include <stdint.h>

static double kelly_fraction(double p, double b, double cap) {
    double f = p - (1.0 - p) / b;
    if (f > cap) f = cap;
    if (f < 0.0) f = 0.0;
    return f;
}

double paper_kelly_backtest(double *probs, double *odds, double *caps, uint32_t n) {
    double equity = 1.0;
    for (uint32_t i = 0; i < n; i++) {
        double f = kelly_fraction(probs[i], odds[i], caps[i]);
        equity *= (1.0 + f * (odds[i] - 1.0) * (probs[i] > 0.5 ? 1.0 : -1.0));
    }
    return equity;
}

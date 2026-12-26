#include "evolve.h"

double stoch_rsi(double rsi, double lo, double hi) {
    if (hi == lo) return 0.0;
    double v = (rsi - lo) / (hi - lo);
    if (v < 0.0) return 0.0;
    if (v > 1.0) return 1.0;
    return v;
}

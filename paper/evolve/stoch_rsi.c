#include <stdint.h>

/* paper-only stochastic RSI; no mainnet, no keys */
double stoch_rsi(double rsi, double lo, double hi) {
    if (hi <= lo) return 0.0;
    double v = (rsi - lo) / (hi - lo);
    if (v < 0.0) v = 0.0;
    if (v > 1.0) v = 1.0;
    return v;
}

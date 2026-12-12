#include <stdint.h>

/* paper-only, simulator backtest */
static inline double vol_kelly(double p, double b, double vol) {
    if (vol <= 0.0) vol = 1.0;
    double q = 1.0 - p;
    double f = (p - q / b) / vol;
    if (f < 0.0) f = 0.0;
    if (f > 1.0) f = 1.0;
    return f;
}

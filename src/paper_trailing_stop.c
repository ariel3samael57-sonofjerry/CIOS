#include <stdint.h>

/* paper-only adaptive ATR multiplier for trailing stops */
double adaptive_atr_mult(double atr, double vol) {
    if (atr <= 0.0) return 1.0;
    double m = 1.0 + (vol / atr) * 0.25;
    return m > 3.0 ? 3.0 : m;
}

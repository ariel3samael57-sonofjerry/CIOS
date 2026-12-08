#include <stdint.h>

static double adaptive_atr_mult(double atr, double vol) {
    if (atr <= 0.0) return 2.0;
    double m = 2.0 + (vol / atr);
    return m > 5.0 ? 5.0 : m;
}

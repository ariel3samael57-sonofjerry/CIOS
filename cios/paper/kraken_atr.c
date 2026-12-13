#include <stdint.h>

static inline double adaptive_atr_mult(double atr, double vol_scale) {
    if (atr <= 0.0) return 1.0;
    double m = 1.0 + (vol_scale / atr);
    if (m < 0.5) m = 0.5;
    if (m > 3.0) m = 3.0;
    return m;
}

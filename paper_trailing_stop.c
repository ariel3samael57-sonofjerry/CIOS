#include <math.h>

/* paper-only adaptive ATR trailing stop */
double paper_trailing_stop_atr_mult(double atr, double vol) {
    if (atr <= 0.0 || vol <= 0.0) return 2.0;
    double ratio = atr / vol;
    if (ratio < 0.5) return 1.5;
    if (ratio > 2.0) return 3.5;
    return 2.0 + ratio * 0.75;
}

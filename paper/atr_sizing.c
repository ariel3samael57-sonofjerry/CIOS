#include <stdint.h>

double atr_position_size(double atr, double equity, double risk_pct) {
    if (atr <= 0.0) return 0.0;
    double risk = equity * risk_pct;
    return risk / atr;
}

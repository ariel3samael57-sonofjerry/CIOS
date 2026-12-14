#include <stdint.h>

double atr_position_size(double equity, double atr, double risk_pct, double mult) {
    if (atr <= 0.0 || equity <= 0.0 || risk_pct <= 0.0) return 0.0;
    double risk_amt = equity * risk_pct;
    return risk_amt / (atr * mult);
}

#include "cios_risk.h"

double cios_paper_size_atr(double equity, double atr, double risk_pct) {
    if (atr <= 0.0) return 0.0;
    double risk_amt = equity * risk_pct;
    return risk_amt / atr;
}

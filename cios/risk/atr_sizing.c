#include "cios.h"

/* ATR-based position sizing (paper only) */
double cios_atr_size(double atr, double risk_pct, double capital) {
    if (atr <= 0.0 || risk_pct <= 0.0 || capital <= 0.0)
        return 0.0;
    return (capital * risk_pct) / atr;
}

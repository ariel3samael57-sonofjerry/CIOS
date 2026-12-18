#include <stdint.h>

/* paper-only VaR position sizing simulator */
double var_position_size(double capital, double var_pct, double risk_pct) {
    if (var_pct <= 0.0 || risk_pct <= 0.0 || capital <= 0.0)
        return 0.0;
    double pos = (capital * risk_pct) / var_pct;
    return pos;
}

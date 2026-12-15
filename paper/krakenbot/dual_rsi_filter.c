#include "cios.h"

/* paper-only dual-timeframe RSI filter */
int dual_rsi_filter(double rsi1h, double rsi4h) {
    if (rsi1h > 50.0 && rsi4h > 50.0) return 1;
    return 0;
}

#include <stdint.h>

/* paper-only, historical ATR, no live orders */
double vol_target_size(double historical_atr, double target_vol, double equity) {
    if (historical_atr <= 0.0 || target_vol <= 0.0 || equity <= 0.0)
        return 0.0;
    return (target_vol / historical_atr) * equity;
}

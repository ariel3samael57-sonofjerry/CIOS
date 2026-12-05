#include <stdint.h>

/* paper-only volatility target sizing; no live */
double paper_vol_target(double realized_vol, double target_vol) {
    if (realized_vol <= 0.0) return 0.0;
    if (target_vol <= 0.0) return 0.0;
    return target_vol / realized_vol;
}

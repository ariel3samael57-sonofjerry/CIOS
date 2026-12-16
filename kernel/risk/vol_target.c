#include <stdint.h>

/* paper-only walk-forward volatility target */
double cios_vol_target(double realized_vol, double target_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    if (target_vol <= 0.0) return 0.0;
    double scale = target_vol / realized_vol;
    if (scale < 0.0) scale = 0.0;
    return equity * scale;
}
#include <stdint.h>

double vol_target_size(double realized_vol, double target_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    return equity * (target_vol / realized_vol);
}

/* extended stub to satisfy existing file */
uint32_t vol_target_scale(uint32_t equity, uint32_t target_vol, uint32_t realized_vol) {
    return vol_target(equity, target_vol, realized_vol);
}

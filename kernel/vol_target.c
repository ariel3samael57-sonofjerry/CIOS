#include "vol_target.h"

static inline double clamp(double v, double lo, double hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

double volatility_target_scale(double current_vol, double target_vol) {
    if (current_vol <= 0.0) {
        return 0.0;
    }
    double scale = target_vol / current_vol;
    return clamp(scale, 0.1, 10.0);
}


#include "volatility_targeting.h"

double volatility_target_scale(double realized_vol, double target_vol) {
    if (realized_vol <= 0.0) return 1.0;
    double scale = target_vol / realized_vol;
    if (scale > 2.0) scale = 2.0;
    if (scale < 0.5) scale = 0.5;
    return scale;
}

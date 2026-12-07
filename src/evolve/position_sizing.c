#include "evolve.h"

double volatility_target_position(double vol, double target_vol, double equity) {
    if (vol <= 0.0) return 0.0;
    double scale = target_vol / vol;
    if (scale > 1.0) scale = 1.0;
    return equity * scale;
}

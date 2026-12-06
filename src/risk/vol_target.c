#include "sizing.h"

double vol_target_alloc(double equity, double vol, double target_vol) {
    if (vol <= 0.0) return 0.0;
    double scale = target_vol / vol;
    if (scale > 1.0) scale = 1.0;
    return equity * scale;
}

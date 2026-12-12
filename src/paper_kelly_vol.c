#include <math.h>
static double kelly_vol_target(double p_win, double odds, double vol, double target_vol) {
    double f = p_win - (1.0 - p_win) / odds;
    if (vol > 0.0) f *= (target_vol / vol);
    return f < 0.0 ? 0.0 : f > 1.0 ? 1.0 : f;
}

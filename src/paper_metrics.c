#include <math.h>

double liquidity_adjusted_sharpe(double ret, double rf, double vol, double liq_factor) {
    if (vol <= 0.0 || liq_factor <= 0.0) return 0.0;
    double excess = ret - rf;
    double base_sharpe = excess / vol;
    return base_sharpe / liq_factor;
}

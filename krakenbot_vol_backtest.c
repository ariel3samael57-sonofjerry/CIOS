#include <stdint.h>

static double vol_target(double vol, double target_vol, double equity) {
    if (vol <= 0.0) return 0.0;
    double lev = target_vol / vol;
    if (lev > 1.0) lev = 1.0;
    return equity * lev;
}

int krakenbot_backtest(const double *rets, int n, double target_vol, double *equity) {
    if (!rets || n <= 0 || !equity) return -1;
    double eq = 10000.0;
    for (int i = 0; i < n; i++) {
        double vol = (i > 0) ? rets[i-1]*rets[i-1] : 0.01;
        double pos = vol_target(vol, target_vol, eq);
        eq += pos * rets[i];
    }
    *equity = eq;
    return 0;
}

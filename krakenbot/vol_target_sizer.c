#include <stdint.h>

/* paper-only volatility-targeted sizing using historical stddev */
double vol_target_size(double hist_stddev, double tgt_vol, double equity) {
    if (hist_stddev <= 0.0) return 0.0;
    double lev = tgt_vol / hist_stddev;
    if (lev < 0.0) lev = 0.0;
    return lev * equity;
}

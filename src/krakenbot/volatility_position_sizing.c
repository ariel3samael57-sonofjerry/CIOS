#include <stdint.h>

/* paper krakenbot only; volatility-adjusted sizing */
double vol_adj_size(double vol, double base) {
    if (vol <= 0.0) return base;
    return base / vol;
}

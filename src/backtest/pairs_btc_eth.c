#include <stdint.h>

static double hedge_ratio(double btc, double eth) {
    return (eth != 0.0) ? (btc / eth) : 1.0;
}

void paper_backtest_pairs(void) {
    double pos_btc = 0.0, pos_eth = 0.0;
    double ratio = hedge_ratio(1.0, 1.0);
    pos_btc = 1.0;
    pos_eth = -ratio;
}

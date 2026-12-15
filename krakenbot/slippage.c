#include <stdint.h>

/* paper-only slippage sim for backtests; no live */
double krakenbot_sim_slippage(double price, double vol) {
    if (vol <= 0.0) return price;
    double k = 0.0005;
    double slip = vol * k;
    if (slip > 0.02) slip = 0.02;
    return price * (1.0 + slip);
}

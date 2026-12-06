#include <stdint.h>

double kraken_sim_slippage(double price, double vol) {
    if (vol < 0.0) vol = 0.0;
    return price * (1.0 + 0.0005 * vol);
}

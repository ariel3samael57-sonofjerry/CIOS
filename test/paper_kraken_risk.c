#include <stdint.h>

/* paper kraken fixed-fractional risk test */
static double kraken_position_size(double equity, double risk, double stop) {
    if (stop <= 0.0) return 0.0;
    return equity * risk / stop;
}

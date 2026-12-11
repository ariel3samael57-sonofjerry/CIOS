#include <stdint.h>

double slippage_sim(double pos_size, double impact_bps) {
    if (pos_size <= 0.0) return 0.0;
    return pos_size * (impact_bps / 10000.0);
}

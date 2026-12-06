#include <stdint.h>

static double partial_scale(double realized_profit) {
    if (realized_profit > 0.05) return 0.5;
    if (realized_profit > 0.02) return 0.25;
    return 0.0;
}

void apply_partial_profit(double* position, double profit) {
    *position *= (1.0 - partial_scale(profit));
}

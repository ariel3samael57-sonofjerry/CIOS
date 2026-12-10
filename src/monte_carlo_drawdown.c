#include <stdint.h>

static double simulate_drawdown_path(uint32_t steps, double vol) {
    double equity = 1.0;
    double max_dd = 0.0;
    double peak = 1.0;
    for (uint32_t i = 0; i < steps; i++) {
        equity *= (1.0 + (vol * 0.01));
        if (equity > peak) peak = equity;
        double dd = (peak - equity) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

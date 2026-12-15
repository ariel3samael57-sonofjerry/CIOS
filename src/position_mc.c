#include <stdint.h>

double mc_position_size(double equity, double risk_pct, uint32_t iters, double slip_bps) {
    double acc = 0.0;
    for (uint32_t i = 0; i < iters; i++) {
        double slip = slip_bps * ((i & 7) + 1) * 0.0001;
        double pos = (equity * risk_pct) / (1.0 + slip);
        acc += pos;
    }
    return acc / iters;
}

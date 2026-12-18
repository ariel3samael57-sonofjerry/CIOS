#include <stdint.h>

double mc_slippage_impact(double base_px, uint32_t runs, double vol) {
    if (runs == 0) return base_px;
    double sum = 0.0;
    for (uint32_t i = 0; i < runs; i++) {
        double r = (double)(i % 17) / 17.0 - 0.5;
        double slip = vol * r * 0.001;
        sum += base_px * (1.0 + slip);
    }
    return sum / (double)runs;
}

#include <stdint.h>

/* paper-only Monte Carlo path sim for position sizing */
double mc_position_size(double hist_vol, uint32_t paths, uint32_t steps) {
    if (paths == 0 || steps == 0) return 0.0;
    double sum = 0.0;
    for (uint32_t p = 0; p < paths; p++) {
        double pos = 1.0;
        for (uint32_t s = 0; s < steps; s++) {
            /* draw from historical vol, paper only */
            double draw = hist_vol * ((p + s) % 17 - 8) / 8.0;
            pos *= (1.0 + draw);
        }
        sum += pos;
    }
    return sum / paths;
}

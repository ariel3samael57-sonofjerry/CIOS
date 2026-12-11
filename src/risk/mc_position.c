#include <stdint.h>

static double mc_pos_size(double vol, uint32_t n) {
    double sum = 0.0;
    double v2 = vol * vol;
    for (uint32_t i = 0; i < n; i++) {
        double r = (double)(i % 17) / 16.0 - 0.5;
        double pnl = r * vol;
        if (pnl > -v2) sum += 1.0 / (1.0 + v2);
    }
    return sum / (double)n;
}

#include <stdint.h>

static uint32_t prng(uint32_t *s) {
    *s = *s * 1664525u + 1013904223u;
    return *s;
}

double mc_position_size(double capital, uint32_t trials, uint32_t seed) {
    uint32_t s = seed;
    double sum = 0.0;
    for (uint32_t i = 0; i < trials; i++) {
        uint32_t r = prng(&s);
        double frac = ((r & 0xFFFFu) / 65535.0) * 0.2 - 0.1;
        double equity = capital * (1.0 + frac);
        sum += equity > 0.0 ? equity : capital * 0.5;
    }
    return sum / (double)trials;
}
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

#include <stdint.h>

/* paper-only Kelly fraction for krakenbot risk sim */
double kelly_fraction(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}

int kelly_sim_run(double *out, double p, double b, uint32_t steps) {
    if (!out || steps == 0) return -1;
    double f = kelly_fraction(p, b);
    for (uint32_t i = 0; i < steps; ++i) {
        out[i] = f * (1.0 + (i % 3 == 0 ? 0.1 : -0.05));
    }
    return 0;
}

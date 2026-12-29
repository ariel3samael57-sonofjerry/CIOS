#include <stdint.h>

static const double P[2][2] = {{0.92, 0.08}, {0.15, 0.85}};

double regime_change_prob(uint8_t steps) {
    double v[2] = {0.5, 0.5};
    for (uint8_t s = 0; s < steps; ++s) {
        double n0 = v[0]*P[0][0] + v[1]*P[1][0];
        double n1 = v[0]*P[0][1] + v[1]*P[1][1];
        v[0] = n0; v[1] = n1;
    }
    return v[1];
}

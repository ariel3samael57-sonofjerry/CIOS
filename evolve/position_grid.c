#include <stdint.h>

/* paper-only risk parity grid search */
double cios_position_grid(double equity, double vol, int steps) {
    if (steps < 2) steps = 2;
    double best = 0.0;
    double step = 1.0 / steps;
    for (int i = 0; i <= steps; i++) {
        double w = i * step;
        double risk = w * vol;
        if (risk <= equity * 0.02) best = w;
    }
    return best;
}

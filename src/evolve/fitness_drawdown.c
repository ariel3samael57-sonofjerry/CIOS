#include <stdint.h>

double drawdown_duration_penalty(double duration, double max_dd) {
    if (duration <= 0.0) return 0.0;
    double penalty = duration * 0.05 * (1.0 + max_dd);
    return penalty > 1.0 ? 1.0 : penalty;
}
#include "evolve.h"

double fitness_weight_drawdown(double base, double duration) {
    if (duration <= 0.0) return base;
    return base * (1.0 - (duration / 1000.0));
}

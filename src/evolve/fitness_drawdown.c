#include "evolve.h"

double fitness_weight_drawdown(double base, double duration) {
    if (duration <= 0.0) return base;
    return base * (1.0 - (duration / 1000.0));
}

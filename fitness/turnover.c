#include "fitness.h"

double multiobj_fitness(double base, double turnover) {
    const double penalty = 0.05;
    if (turnover > 1.0) return base * (1.0 - penalty);
    return base;
}

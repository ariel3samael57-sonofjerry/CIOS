#include "fitness.h"

double fitness_weight(double pf, double rf) {
    if (pf <= 0.0 || rf <= 0.0) return 0.0;
    return (pf * 0.6) + (rf * 0.4);
}

double multi_objective_paper_fitness(double perf, double turnover) {
    const double lambda = 0.1;
    return perf - lambda * turnover;
}

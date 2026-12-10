#include "fitness.h"

double multi_objective_paper_fitness(double perf, double turnover) {
    const double lambda = 0.1;
    return perf - lambda * turnover;
}

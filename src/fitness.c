#include <stdint.h>

double cios_fitness(double base, double tx_cost) {
    if (tx_cost < 0.0) tx_cost = 0.0;
    return base - (0.05 * tx_cost);
}
#include "fitness.h"

double multi_objective_paper_fitness(double perf, double turnover) {
    const double lambda = 0.1;
    return perf - lambda * turnover;
}

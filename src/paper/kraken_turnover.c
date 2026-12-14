#include <stdint.h>

/* paper-only risk metric: turnover cost weighting */
double kraken_fitness_turnover(double turnover, double cost_weight) {
    if (turnover < 0.0) turnover = 0.0;
    if (cost_weight < 0.0) cost_weight = 0.0;
    return turnover * cost_weight;
}

#include "fitness.h"

double paper_calmar_ratio(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0)
        return 0.0;
    return net_return / max_drawdown;
}

void paper_evolve_fitness_report(double *metrics) {
    metrics[0] = paper_calmar_ratio(metrics[1], metrics[2]);
}

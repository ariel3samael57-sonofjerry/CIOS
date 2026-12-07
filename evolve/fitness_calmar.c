#include <stdint.h>

double paper_fitness_calmar(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return net_return / max_drawdown;
}

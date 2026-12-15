#include <math.h>

double calmar_ratio(double max_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return max_return / max_drawdown;
}

void paper_fitness_report(double max_return, double max_drawdown) {
    double calmar = calmar_ratio(max_return, max_drawdown);
    /* emit calmar only; paper metric */
}

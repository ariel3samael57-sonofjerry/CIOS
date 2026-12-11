double evolve_fitness_calmar(double ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ret / max_dd;
}
#include "evolve.h"

static double calmar_ratio(double ret, double mdd) {
    return (mdd > 0.0) ? (ret / mdd) : 0.0;
}

double evolve_fitness_calmar(const struct metrics *m) {
    return calmar_ratio(m->net_return, m->max_drawdown);
}

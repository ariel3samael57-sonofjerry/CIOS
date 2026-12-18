#include <cios/fitness.h>

double paper_fitness_calmar(double ann_return, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ann_return / max_dd;
}

double cios_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}

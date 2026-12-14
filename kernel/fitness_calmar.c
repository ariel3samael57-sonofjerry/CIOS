static double calmar_penalty(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    double calmar = ret / mdd;
    return (calmar < 0.0) ? -calmar : 0.0;
}

double fitness_extend(double base, double ret, double mdd) {
    return base - calmar_penalty(ret, mdd);
}
#include "fitness.h"

double calmar_weight(double ret, double mdd, double w) {
    if (mdd <= 0.0) return 0.0;
    return w * (ret / mdd);
}

void multi_obj_paper(double *scores, size_t n) {
    scores[0] += calmar_weight(scores[1], scores[2], 0.3);
}

#include "fitness.h"

double calmar_weight(double ret, double mdd, double w) {
    if (mdd <= 0.0) return 0.0;
    return w * (ret / mdd);
}

void multi_obj_paper(double *scores, size_t n) {
    scores[0] += calmar_weight(scores[1], scores[2], 0.3);
}

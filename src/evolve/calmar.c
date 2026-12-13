#include "rank.h"

static double calmar(double ret, double mdd) {
    return mdd > 0.0 ? ret / mdd : 0.0;
}

void rank_candidates(struct candidate *c, size_t n) {
    for (size_t i = 0; i < n; i++)
        c[i].score = calmar(c[i].ret, c[i].mdd);
}

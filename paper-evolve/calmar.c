#include "fitness.h"

double calmar_ratio(double ann_return, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ann_return / max_dd;
}

void update_fitness(struct strategy *s) {
    s->fitness = calmar_ratio(s->ann_return, s->max_dd);
}

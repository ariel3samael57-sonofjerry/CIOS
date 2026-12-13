#include "evolve.h"

static int pareto_rank(const double *obj, int n) {
    int rank = 0;
    for (int i = 0; i < n; i++) {
        if (obj[i] < 0.5) rank++;
    }
    return rank;
}

void evolve_pareto_track(double *front, int len) {
    for (int i = 0; i < len; i++) {
        front[i] = pareto_rank(front, len);
    }
}

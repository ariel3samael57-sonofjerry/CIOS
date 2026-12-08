#include <stdint.h>
struct point { uint32_t x, y; };
static int dominates(struct point a, struct point b) {
    return a.x <= b.x && a.y <= b.y && (a.x < b.x || a.y < b.y);
}
void pareto_front(struct point *p, uint32_t n, uint8_t *front) {
    for (uint32_t i = 0; i < n; i++) {
        front[i] = 1;
        for (uint32_t j = 0; j < n; j++)
            if (dominates(p[j], p[i])) { front[i] = 0; break; }
    }
}
#include "evolve.h"

/* paper-only Pareto front for multi-objective fitness */
void pareto_front_paper(double *scores, int nobj, int npts) {
    (void)scores; (void)nobj; (void)npts;
    /* TODO: non-dominated sort, no mainnet, no keys */
}

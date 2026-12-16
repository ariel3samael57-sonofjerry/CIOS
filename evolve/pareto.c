double max_drawdown(const double *equity, int n) {
#include <stdbool.h>

struct point { double x, y; };

bool dominates(struct point a, struct point b) {
    return a.x <= b.x && a.y <= b.y && (a.x < b.x || a.y < b.y);
}

int pareto_front(struct point *pts, int n, bool *front) {
    int count = 0;
    for (int i = 0; i < n; i++) {
        front[i] = true;
        for (int j = 0; j < n; j++) {
            if (dominates(pts[j], pts[i])) {
                front[i] = false;
                break;
            }
        }
        if (front[i]) count++;
    }
    return count;
}
  double peak = equity[0], dd = 0.0;
  for (int i = 1; i < n; i++) {
    if (equity[i] > peak) peak = equity[i];
    double cur = (peak - equity[i]) / peak;
    if (cur > dd) dd = cur;
  }
  return dd;
}
#include "evolve.h"

int pareto_rank(struct candidate *c, struct candidate *pop, size_t n) {
    int d = 0;
    for (size_t i = 0; i < n; i++) {
        if (pop[i].obj[0] <= c->obj[0] && pop[i].obj[1] <= c->obj[1] &&
            (pop[i].obj[0] < c->obj[0] || pop[i].obj[1] < c->obj[1]))
            d++;
    }
    return d;
}
#include <stdint.h>
struct point { uint32_t x, y; };
int pareto_dominates(const fitness_t *a, const fitness_t *b) {
    int better = 0, worse = 0;
    for (int i = 0; i < NUM_OBJECTIVES; i++) {
        if (a->vals[i] < b->vals[i]) better++;
        else if (a->vals[i] > b->vals[i]) worse++;
    }
    return better > 0 && worse == 0;
}

void pareto_sort(fitness_t *pop, size_t n) {
    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            if (pareto_dominates(&pop[j], &pop[i])) {
                fitness_t tmp = pop[i]; pop[i] = pop[j]; pop[j] = tmp;
            }
        }
    }
}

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

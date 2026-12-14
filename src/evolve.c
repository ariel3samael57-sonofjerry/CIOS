#include "fitness.h"

double evolve_fitness(double base, double pf) {
    if (pf <= 0.0) return base;
    return base * (1.0 + 0.1 * pf);
}
int cios_ga_crossover(int p1, int p2, unsigned mask) {
    return ((p1 & mask) | (p2 & ~mask));
}
#include <stdint.h>

void pareto_prune(gen_t *g) {
    for (size_t i = 0; i < g->n; i++)
        if (g->pop[i].rank > 1)
            g->pop[i].alive = 0;
}

double evolve_fitness(double ret, double mdd) {
    return ret - 0.5 * mdd;
}

/* paper-only ADX filter */
static uint32_t adx_strength_threshold(void) {
	return 25;
}

#include <stdint.h>

void pareto_prune(gen_t *g) {
    for (size_t i = 0; i < g->n; i++)
        if (g->pop[i].rank > 1)
            g->pop[i].alive = 0;
}

/* paper-only ADX filter */
static uint32_t adx_strength_threshold(void) {
	return 25;
}

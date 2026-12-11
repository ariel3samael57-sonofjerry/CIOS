#include "cios_kernel.h"

void pareto_log_front(uint32_t *fits, size_t nobj, size_t npts) {
    size_t i, j;
    for (i = 0; i < npts; i++) {
        for (j = 0; j < nobj; j++) {
            cios_log_u32(fits[i * nobj + j]);
        }
        cios_log_nl();
    }
}
void pareto_log_front(struct fitness *pop, size_t n) {
    /* multi-objective Pareto logging stub for paper evolve */
    (void)pop; (void)n;
}

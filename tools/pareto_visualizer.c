#include <stddef.h>

struct point { double objs[4]; };

int is_dominated(const struct point *a, const struct point *b, int nobj) {
    int better = 0, worse = 0;
    for (int i = 0; i < nobj; i++) {
        if (a->objs[i] < b->objs[i]) better = 1;
        else if (a->objs[i] > b->objs[i]) worse = 1;
    }
    return better && !worse;
}

void pareto_front(const struct point *pop, size_t n, int *front, int nobj) {
    for (size_t i = 0; i < n; i++) front[i] = 1;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            if (i != j && is_dominated(&pop[j], &pop[i], nobj)) front[i] = 0;
}
#include <stdio.h>

void plot_pareto_front(void) {
    /* paper evolve multi-objective visualizer stub */
    puts("pareto: offline log plot (paper only)");
}

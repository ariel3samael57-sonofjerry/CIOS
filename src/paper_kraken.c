/* Paper Kraken: multi-objective Pareto front (paper only) */
#include <stddef.h>

struct point { double objs[4]; };

void pareto_front(const struct point *p, size_t n, int *front) {
    for (size_t i = 0; i < n; i++) front[i] = 1;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            if (i != j && p[j].objs[0] <= p[i].objs[0] &&
                p[j].objs[1] <= p[i].objs[1]) front[i] = 0;
}

#include <stdbool.h>

struct point { int objs[2]; };

bool dominates(struct point a, struct point b) {
    return (a.objs[0] <= b.objs[0] && a.objs[1] <= b.objs[1]) &&
           (a.objs[0] < b.objs[0] || a.objs[1] < b.objs[1]);
}

int pareto_prune(struct point *pop, int n) {
    int w = 0;
    for (int i = 0; i < n; i++) {
        bool dom = false;
        for (int j = 0; j < n; j++) if (dominates(pop[j], pop[i])) { dom = true; break; }
        if (!dom) pop[w++] = pop[i];
    }
    return w;
}

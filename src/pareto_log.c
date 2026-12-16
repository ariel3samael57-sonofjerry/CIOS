void pareto_front_log(double *objs, int n, int m) {
    for (int i = 0; i < n; i++) {
        int dom = 0;
        for (int j = 0; j < n; j++) {
            if (j == i) continue;
            int better = 0;
            for (int k = 0; k < m; k++) if (objs[j*m+k] < objs[i*m+k]) better++;
            if (better == m) { dom = 1; break; }
        }
        if (!dom) { /* log non-dominated */ }
    }
}
#include <stdint.h>

/* paper-only multi-objective Pareto logging for evolve runs */
void pareto_log_front(uint32_t *fits, uint32_t n, uint32_t objs) {
    uint32_t i, j, dom;
    for (i = 0; i < n; i++) {
        dom = 0;
        for (j = 0; j < n; j++) {
            if (j != i && fits[j*objs] <= fits[i*objs] &&
                fits[j*objs+1] <= fits[i*objs+1]) dom = 1;
        }
        if (!dom) { /* log non-dominated */ }
    }
}

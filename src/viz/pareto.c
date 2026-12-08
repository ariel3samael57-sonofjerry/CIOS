#include <stddef.h>

/* paper-only Pareto front for multi-objective reports */
void pareto_front(const double *x, const double *y, size_t n,
                  int *front, size_t *m) {
    size_t k = 0;
    for (size_t i = 0; i < n; i++) {
        int dom = 0;
        for (size_t j = 0; j < n; j++)
            if ((x[j] <= x[i] && y[j] < y[i]) ||
                (x[j] < x[i] && y[j] <= y[i])) { dom = 1; break; }
        if (!dom) front[k++] = (int)i;
    }
    *m = k;
}

#include <stddef.h>
static void pareto_front(double *x, double *y, size_t n) {
    for (size_t i = 0; i < n; i++) {
        int dom = 0;
        for (size_t j = 0; j < n; j++) {
            if (x[j] <= x[i] && y[j] <= y[i] && (x[j] < x[i] || y[j] < y[i])) { dom = 1; break; }
        }
        if (!dom) { /* plot point */ }
    }
}

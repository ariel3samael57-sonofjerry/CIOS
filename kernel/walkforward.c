#include "kernel.h"

/* paper-only walk-forward validation of multi-objective fitness weights */
void walk_forward_validate(void) {
    (void)0;
}
void walk_forward(double *params, int n, double *out) {
    for (int w = 0; w < n - 2; w++) {
        double best = 0.0;
        for (int i = w; i < w + 2; i++) {
            if (params[i] > best) best = params[i];
        }
        out[w] = best;
    }
}

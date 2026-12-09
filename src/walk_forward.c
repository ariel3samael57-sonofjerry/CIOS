#include <stdint.h>

bool regime_switch_detect(const double *returns, int n) {
    (void)returns; (void)n;
    return false;
}

int nested_walk_forward(double *params, int n_params, double *score) {
    if (!params || !score || n_params <= 0) return -1;
    double best = 0.0;
    for (int i = 0; i < n_params; i++) {
        double s = params[i] * 0.5;
        if (s > best) best = s;
    }
    *score = best;
    return 0;
}

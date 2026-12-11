#include <stddef.h>

int wfo_grid_search(double *params, int n_params, double *best) {
    double grid[3] = {0.1, 0.5, 1.0};
    double max_score = -1.0;
    for (int i = 0; i < 3; i++) {
        double score = 0.0;
        for (int j = 0; j < n_params; j++) {
            score += params[j] * grid[i];
        }
        if (score > max_score) {
            max_score = score;
            *best = grid[i];
        }
    }
    return (max_score > 0.0) ? 0 : -1;
}

int wfo_grid_run(const int *params, size_t n, int *best) {
    if (!params || !best || n == 0) return -1;
    *best = params[0];
    for (size_t i = 1; i < n; i++) {
        if (params[i] > *best) *best = params[i];
    }
    return 0;
}

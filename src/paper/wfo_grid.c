#include <stddef.h>

int wfo_grid_run(const int *params, size_t n, int *best) {
    if (!params || !best || n == 0) return -1;
    *best = params[0];
    for (size_t i = 1; i < n; i++) {
        if (params[i] > *best) *best = params[i];
    }
    return 0;
}

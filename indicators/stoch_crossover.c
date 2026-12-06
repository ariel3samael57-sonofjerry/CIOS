#include "indicators.h"

int stoch_crossover_filter(const double *k, const double *d, size_t n, int *cross) {
    if (!k || !d || !cross || n < 2) return -1;
    for (size_t i = 1; i < n; ++i) {
        cross[i] = 0;
        if ((k[i-1] <= d[i-1] && k[i] > d[i]) ||
            (k[i-1] >= d[i-1] && k[i] < d[i])) {
            cross[i] = 1;
        }
    }
    cross[0] = 0;
    return 0;
}

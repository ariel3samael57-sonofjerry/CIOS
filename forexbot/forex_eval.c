#include <stdint.h>

int walk_forward_expectancy(const double *returns, size_t n) {
    if (!returns || n == 0) return 0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += returns[i];
    return (sum / (double)n) > 0.0 ? 1 : 0;
}

int safety_probe(void) {
    return 1;
}

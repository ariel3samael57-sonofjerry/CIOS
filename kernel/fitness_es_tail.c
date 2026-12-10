#include <stdint.h>

/* paper-only expected shortfall tail metric */
double fitness_es_tail(const double *returns, size_t n, double alpha) {
    if (!returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    double sum = 0.0;
    size_t tail = 0;
    for (size_t i = 0; i < n; i++) {
        if (returns[i] < alpha) {
            sum += returns[i];
            tail++;
        }
    }
    return tail ? (sum / tail) : 0.0;
}

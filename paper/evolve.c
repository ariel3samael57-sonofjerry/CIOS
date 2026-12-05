#include <stdint.h>

double mtf_corr_filter(double *tf1, double *tf2, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += tf1[i] * tf2[i];
    }
    return sum / n;
}

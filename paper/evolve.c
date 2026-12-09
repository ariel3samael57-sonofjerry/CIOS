int paper_evolve_momentum_filter(int m) {
    static int persist = 0;
    if (m > 0) persist = 1;
    else if (m < 0) persist = 0;
    return persist;
}
#include <stdint.h>

double mtf_corr_filter(double *tf1, double *tf2, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += tf1[i] * tf2[i];
    }
    return sum / n;
}

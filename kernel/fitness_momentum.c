#include <stdint.h>

static double momentum_oscillator(const double *series, int len) {
    if (len < 2) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < len; i++) sum += series[i] - series[i-1];
    return sum / (len - 1);
}

double fitness_add_momentum(const double *inputs, int n) { return momentum_oscillator(inputs, n); }

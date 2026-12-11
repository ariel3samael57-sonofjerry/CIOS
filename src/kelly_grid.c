#include <stddef.h>

double kelly_grid(double p, double b, double step, size_t n, double *out) {
    if (!out || step <= 0.0 || n == 0) return 0.0;
    double best = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double f = (double)i * step;
        if (f > 1.0) f = 1.0;
        double g = p * f - (1.0 - p) * f / b;
        out[i] = g;
        if (g > best) best = g;
    }
    return best;
}

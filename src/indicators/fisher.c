#include <math.h>

/* paper-only Fisher transform oscillator for fitness */
double cios_fisher_osc(double price_norm) {
    if (price_norm <= -1.0 || price_norm >= 1.0) return 0.0;
    double x = price_norm;
    return 0.5 * log((1.0 + x) / (1.0 - x));
}

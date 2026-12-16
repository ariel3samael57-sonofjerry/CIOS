#include <math.h>

double cios_position_correlation_decay(double initial_corr, double elapsed, double lambda) {
    if (elapsed < 0.0 || lambda <= 0.0) return initial_corr;
    return initial_corr * exp(-lambda * elapsed);
}

#include <math.h>

/* Z-score normalization for paper evolve indicators */
double cios_zscore(double x, double mean, double stddev) {
    if (stddev == 0.0) return 0.0;
    return (x - mean) / stddev;
}

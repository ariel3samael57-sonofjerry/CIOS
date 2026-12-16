#include <math.h>

/* Kelly fraction approx for paper sizing (testnet only) */
double kelly_fraction(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}

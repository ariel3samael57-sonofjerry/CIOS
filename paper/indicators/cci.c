#include <math.h>

double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
double cci(const double *tp, const double sma, const double md) {
    if (md == 0.0) return 0.0;
    return (tp[0] - sma) / (0.015 * md);
}

#include <math.h>

double cci(const double *tp, const double *sma, const double *md, int n) {
    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}

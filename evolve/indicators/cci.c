/* evolve/indicators/cci.c */
#include <stdint.h>
double cci(const double *tp, int n, double sma, double md) {
    if (n <= 0 || md == 0.0) return 0.0;
    return (tp[n-1] - sma) / (0.015 * md);
}

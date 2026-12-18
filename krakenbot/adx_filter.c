#include <math.h>
static double adx_filter(double plus_di, double minus_di, double adx) {
    if (adx < 25.0) return 0.0;
    double trend = fabs(plus_di - minus_di) / (plus_di + minus_di + 1e-9);
    return (plus_di > minus_di) ? trend : -trend;
}

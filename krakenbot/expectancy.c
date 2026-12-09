#include <stdint.h>

double funding_adjusted_expectancy(double wr, double aw, double al, double fr) {
    double e = wr * aw - (1.0 - wr) * al;
    return e - fr;
}

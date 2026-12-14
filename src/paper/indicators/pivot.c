#include <stdint.h>

void pivot_levels(double high, double low, double close,
                  double *pp, double *r1, double *s1) {
    *pp = (high + low + close) / 3.0;
    *r1 = 2.0 * *pp - low;
    *s1 = 2.0 * *pp - high;
}

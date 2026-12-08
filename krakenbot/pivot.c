#include <stdint.h>

void pivot_sr(double h, double l, double c, double *s, double *r) {
    double p = (h + l + c) / 3.0;
    *s = 2.0 * p - h;
    *r = 2.0 * p - l;
}

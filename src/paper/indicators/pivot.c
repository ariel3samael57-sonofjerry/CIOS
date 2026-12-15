#include <stdint.h>

double pivot_pp(double h, double l, double c) { return (h + l + c) / 3.0; }
double pivot_s1(double h, double l, double c) { double p = pivot_pp(h, l, c); return 2 * p - h; }
double pivot_r1(double h, double l, double c) { double p = pivot_pp(h, l, c); return 2 * p - l; }

void pivot_levels(double high, double low, double close,
                  double *pp, double *r1, double *s1) {
    *pp = (high + low + close) / 3.0;
    *r1 = 2.0 * *pp - low;
    *s1 = 2.0 * *pp - high;
}

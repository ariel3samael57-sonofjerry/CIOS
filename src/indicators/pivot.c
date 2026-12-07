#include <stdint.h>

static inline double pivot_point(double h, double l, double c) {
    return (h + l + c) / 3.0;
}

static inline double r1(double pp, double h, double l) {
    return 2.0 * pp - l;
}

static inline double s1(double pp, double h, double l) {
    return 2.0 * pp - h;
}

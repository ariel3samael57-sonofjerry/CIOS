#include <stdint.h>

typedef struct {
    double pivot;
    double r1, r2, r3;
    double s1, s2, s3;
} pivot_levels_t;

static inline pivot_levels_t pivot_point_levels(double high, double low, double close) {
    pivot_levels_t p;
    p.pivot = (high + low + close) / 3.0;
    p.r1 = 2.0 * p.pivot - low;
    p.s1 = 2.0 * p.pivot - high;
    p.r2 = p.pivot + (high - low);
    p.s2 = p.pivot - (high - low);
    p.r3 = high + 2.0 * (p.pivot - low);
    p.s3 = low - 2.0 * (high - p.pivot);
    return p;
}

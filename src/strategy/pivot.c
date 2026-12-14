#include <stdint.h>

typedef struct {
    double pivot;
    double s1, s2, s3;
    double r1, r2, r3;
} PivotLevels;

static inline PivotLevels pivot_levels(double high, double low, double close) {
    PivotLevels p;
    p.pivot = (high + low + close) / 3.0;
    p.r1 = 2.0 * p.pivot - low;
    p.s1 = 2.0 * p.pivot - high;
    p.r2 = p.pivot + (high - low);
    p.s2 = p.pivot - (high - low);
    p.r3 = high + 2.0 * (p.pivot - low);
    p.s3 = low - 2.0 * (high - p.pivot);
    return p;
}

#include <stdint.h>

typedef struct {
    double pivot, r1, s1, r2, s2;
} PivotLevels;

static inline PivotLevels pivot_levels(double h, double l, double c) {
    PivotLevels p;
    p.pivot = (h + l + c) / 3.0;
    p.r1 = 2.0 * p.pivot - l;
    p.s1 = 2.0 * p.pivot - h;
    p.r2 = p.pivot + (h - l);
    p.s2 = p.pivot - (h - l);
    return p;
}

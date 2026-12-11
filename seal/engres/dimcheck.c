#include <stdint.h>

typedef struct { int64_t m, s, a; } units;

static inline int units_eq(units x, units y) {
    return x.m == y.m && x.s == y.s && x.a == y.a;
}

int dim_check(units lhs, units rhs) {
    return units_eq(lhs, rhs);
}

units dim_mul(units x, units y) {
    units r = {x.m + y.m, x.s + y.s, x.a + y.a};
    return r;
}

units dim_add(units x, units y) {
    return units_eq(x, y) ? x : (units){0,0,0};
}

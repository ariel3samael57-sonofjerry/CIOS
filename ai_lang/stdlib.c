#include <stdint.h>

static inline int dim_check(int64_t a, int64_t b) {
    return a == b ? 0 : -1;
}

double unit_lit(double v, int64_t unit) { return v; }

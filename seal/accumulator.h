#ifndef SEAL_ACCUMULATOR_H
#define SEAL_ACCUMULATOR_H

#include <stdint.h>

#define SEAL_ACCUM_RANGE_CHECKED(acc, val, min, max) \
    do { \
        _Static_assert((min) < (max), "range invalid"); \
        if ((val) >= (min) && (val) <= (max)) (acc) += (val); \
    } while (0)

static inline int64_t seal_accum(int64_t v, int64_t lo, int64_t hi) {
    int64_t a = 0;
    SEAL_ACCUM_RANGE_CHECKED(a, v, lo, hi);
    return a;
}

#endif

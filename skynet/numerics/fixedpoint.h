#ifndef SKYNET_NUMERICS_FIXEDPOINT_H
#define SKYNET_NUMERICS_FIXEDPOINT_H
#include <stdint.h>
static inline int64_t fp_mul(int64_t a, int64_t b, int shift) {
    return (a * b) >> shift;
}
static inline int64_t fp_add(int64_t a, int64_t b) {
    return a + b;
}
#endif
#ifndef SKYNET_NUMERICS_FIXEDPOINT_H
#define SKYNET_NUMERICS_FIXEDPOINT_H
#include <stdint.h>
typedef int32_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (int32_t)(((int64_t)a * b) >> 16); }
#endif

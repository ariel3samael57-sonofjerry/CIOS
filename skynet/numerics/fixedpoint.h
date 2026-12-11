#ifndef SKYNET_NUMERICS_FIXEDPOINT_H
#define SKYNET_NUMERICS_FIXEDPOINT_H
#include <stdint.h>
typedef int32_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (int32_t)(((int64_t)a * b) >> 16); }
#endif

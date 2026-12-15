#ifndef SKYNET_NUMERICS_FIXED_DECIMAL_H
#define SKYNET_NUMERICS_FIXED_DECIMAL_H
#include <stdint.h>
typedef int64_t fixed_t;
#define FIXED_SCALE 1000000LL
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) / FIXED_SCALE; }
#endif

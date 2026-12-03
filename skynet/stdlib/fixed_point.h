#ifndef SKYNET_FIXED_POINT_H
#define SKYNET_FIXED_POINT_H
#include <stdint.h>
typedef int64_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b, int shift) { return (a * b) >> shift; }
#endif

/* fixed-point Q16.16 primitive for dimensional analysis */
typedef int32_t q1616_t;
static inline q1616_t q_mul(q1616_t a, q1616_t b) {
    return (q1616_t)(((int64_t)a * b) >> 16);
}
static inline q1616_t q_add(q1616_t a, q1616_t b) { return a + b; }

#ifndef SKYNET_FIXED_POINT_H
#define SKYNET_FIXED_POINT_H
#include <stdint.h>
typedef int64_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b, int shift) { return (a * b) >> shift; }
#endif

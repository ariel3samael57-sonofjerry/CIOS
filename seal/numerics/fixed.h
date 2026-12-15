#ifndef SEAL_NUMERICS_FIXED_H
#define SEAL_NUMERICS_FIXED_H
#include <stdint.h>
typedef int32_t fixed_t;
#define FIXED_SHIFT 16
static inline fixed_t fixed_add(fixed_t a, fixed_t b){return a+b;}
static inline fixed_t fixed_sub(fixed_t a, fixed_t b){return a-b;}
static inline fixed_t fixed_mul(fixed_t a, fixed_t b){return (fixed_t)(((int64_t)a*b)>>FIXED_SHIFT);}
#endif

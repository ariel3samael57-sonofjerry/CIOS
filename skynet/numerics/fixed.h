#ifndef SKY_FIXED_H
#define SKY_FIXED_H
#include <stdint.h>
typedef int64_t fixed_t;
#define FIXED_SHIFT 32
static inline fixed_t fixed_add(fixed_t a, fixed_t b){return a+b;}
static inline fixed_t fixed_mul(fixed_t a, fixed_t b){return (a*b)>>FIXED_SHIFT;}
typedef struct {
    int64_t value;
    int8_t  scale;
    uint8_t unit;
} sky_fixed_t;
sky_fixed_t sky_fixed_from(int64_t v, int8_t s, uint8_t u);
#endif

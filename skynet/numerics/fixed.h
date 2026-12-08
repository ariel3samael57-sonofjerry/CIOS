#ifndef SKY_FIXED_H
#define SKY_FIXED_H
#include <stdint.h>
typedef struct {
    int64_t value;
    int8_t  scale;
    uint8_t unit;
} sky_fixed_t;
sky_fixed_t sky_fixed_from(int64_t v, int8_t s, uint8_t u);
#endif

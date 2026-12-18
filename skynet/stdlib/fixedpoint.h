#ifndef SKYNET_FIXEDPOINT_H
#define SKYNET_FIXEDPOINT_H
#include <stdint.h>
#include <stdint.h>

typedef struct {
    int64_t value;
    uint8_t scale;
} fixed_t;

fixed_t fixed_from_int(int64_t v, uint8_t scale);
int64_t fixed_to_int(fixed_t f);

#include <stdint.h>

typedef struct {
    int64_t v;
    uint32_t unit;
} fixed_t;

fixed_t fixed_mul(fixed_t a, fixed_t b);
typedef int32_t q16_16_t;
q16_16_t q16_16_add(q16_16_t a, q16_16_t b);
q16_16_t q16_16_mul(q16_16_t a, q16_16_t b);
#endif

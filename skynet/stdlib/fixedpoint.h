#ifndef SKYNET_FIXEDPOINT_H
#define SKYNET_FIXEDPOINT_H
#include <stdint.h>
typedef int32_t q16_16_t;
q16_16_t q16_16_add(q16_16_t a, q16_16_t b);
q16_16_t q16_16_mul(q16_16_t a, q16_16_t b);
#endif

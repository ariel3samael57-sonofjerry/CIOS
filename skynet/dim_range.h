#ifndef SKYNET_DIM_RANGE_H
#define SKYNET_DIM_RANGE_H
#include <stdint.h>
typedef struct { int64_t v; } meter_t;
typedef struct { int64_t v; } second_t;
static inline meter_t meter(int64_t x) { return (meter_t){x}; }
static inline second_t second(int64_t x) { return (second_t){x}; }
static inline meter_t add_m(meter_t a, meter_t b) { return (meter_t){a.v + b.v}; }
#endif

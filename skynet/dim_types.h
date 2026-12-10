#ifndef SKYNET_DIM_TYPES_H
#define SKYNET_DIM_TYPES_H

typedef struct { double v; } meter_t;
typedef struct { double v; } second_t;
typedef struct { double v; } kilogram_t;

static inline meter_t meter(double v) { meter_t m = {v}; return m; }
static inline second_t second(double v) { second_t s = {v}; return s; }

#endif

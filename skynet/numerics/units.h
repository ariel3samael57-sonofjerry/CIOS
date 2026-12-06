#ifndef SKYNET_NUMERICS_UNITS_H
#define SKYNET_NUMERICS_UNITS_H

typedef struct {
    double value;
    int dims[7];
} Quantity;

Quantity q_make(double v, const int* d);
int q_compatible(const Quantity* a, const Quantity* b);

#endif
#ifndef SKYNET_NUMERICS_UNITS_H
#define SKYNET_NUMERICS_UNITS_H

typedef struct { double v; } meter_t;
typedef struct { double v; } second_t;
typedef struct { double v; } kilogram_t;

static inline meter_t meter(double v) { meter_t m = {v}; return m; }

#endif

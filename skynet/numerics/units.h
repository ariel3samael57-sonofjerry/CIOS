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

typedef enum { UNIT_NONE=0, UNIT_M=1, UNIT_KG=2, UNIT_S=3 } unit_t;

typedef struct { unit_t u; int exp; } dim_t;

static inline int dim_check(dim_t a, dim_t b) {
    return a.u == b.u && a.exp == b.exp;
}

static inline dim_t dim_mul(dim_t a, dim_t b) {
    if (a.u == UNIT_NONE) return b;
    if (b.u == UNIT_NONE) return a;
    return (dim_t){UNIT_NONE, 0};
}

#endif

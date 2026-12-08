/* SEAL units-aware numerics (freestanding C11) */
typedef struct { double v; int u; } seal_num;
static inline seal_num seal_num_add(seal_num a, seal_num b) { return (seal_num){a.v+b.v, a.u}; }
static inline seal_num seal_num_mul(seal_num a, seal_num b) { return (seal_num){a.v*b.v, a.u+b.u}; }
#ifndef SEAL_UNITS_H
#define SEAL_UNITS_H


typedef struct {
    double data[4];
} units_matrix_t;
typedef struct {
    int length;
    int mass;
    int time;
} dim_t;

dim_t dim_add(dim_t a, dim_t b);

#endif

#ifndef SKYNET_NUMERICS_DIM_H
#define SKYNET_NUMERICS_DIM_H
typedef struct { double v; } dim_t;
#define DIM(x) ((dim_t){(x)})
static inline dim_t dim_add(dim_t a, dim_t b) { return DIM(a.v + b.v); }
#endif

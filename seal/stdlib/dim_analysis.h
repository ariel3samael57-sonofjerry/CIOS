#ifndef SEAL_DIM_ANALYSIS_H
#define SEAL_DIM_ANALYSIS_H

typedef struct { long exp[7]; } dim_t;
static inline dim_t dim_mul(dim_t a, dim_t b) { return a; }
static inline dim_t dim_div(dim_t a, dim_t b) { return a; }

#endif

#ifndef SEAL_SCALAR_DIM_H
#define SEAL_SCALAR_DIM_H

typedef struct {
    long value;
    int  dim[7];
} seal_scalar_t;

seal_scalar_t seal_dim_mul(seal_scalar_t a, seal_scalar_t b);

#endif

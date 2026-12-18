#include "scalar.h"
typedef struct { scalar v; int dim[3]; } dim_scalar;
dim_scalar dim_mul(dim_scalar a, dim_scalar b) {
    dim_scalar r = {a.v * b.v, {a.dim[0]+b.dim[0], a.dim[1]+b.dim[1], a.dim[2]+b.dim[2]}};
    return r;
}

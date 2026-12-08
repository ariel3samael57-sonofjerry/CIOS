#include <stdint.h>

/* SEAL units/dim stub (paper/testnet only) */
typedef int64_t dim_t;

dim_t dim_mul(dim_t a, dim_t b) { return a * b; }
dim_t dim_div(dim_t a, dim_t b) { return b ? a / b : 0; }

/* fixed-point numerics with units (dimensional) */
#include <stdint.h>
typedef int64_t fp_t;
static inline fp_t fp_mul(fp_t a, fp_t b) { return (a * b) >> 32; }
static inline fp_t fp_div(fp_t a, fp_t b) { return (a << 32) / b; }
/* gap: no unit tags yet; report: add enum dim_t next */

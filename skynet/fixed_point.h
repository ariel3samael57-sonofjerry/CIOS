#ifndef SKYNET_FIXED_POINT_H
#define SKYNET_FIXED_POINT_H

typedef int32_t fixed_t;
#define FIXED_SHIFT 16
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT); }
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
typedef struct {
    long long value;
    int scale;
    int dim[3];
} fixed_t;

fixed_t fixed_mul(fixed_t a, fixed_t b);
int fixed_dim_check(fixed_t a, fixed_t b);

#endif

#endif
typedef struct { int64_t v; uint32_t tag; } fixed_t;
static inline fixed_t fixed_make(int64_t v, uint32_t t){ fixed_t f={v,t}; return f; }
#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16
#define FIXED_ONE (1 << FIXED_SHIFT)

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    return a + b;
}
#endif

#endif

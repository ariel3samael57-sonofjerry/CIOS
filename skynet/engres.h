/* skynet/engres.h: fixed-point with ENGRES unit tags (paper only) */
#ifndef SKYNET_ENGRES_H
#define SKYNET_ENGRES_H
#include <stdint.h>
typedef int64_t engres_t;
static inline engres_t engres_from_i64(int64_t v) { return v << 16; }
static inline int64_t engres_to_i64(engres_t f) { return f >> 16; }
#endif
#ifndef SKYNET_ENGRES_H
#define SKYNET_ENGRES_H

typedef int32_t engres_fixed_t;
static inline engres_fixed_t engres_from_int(int32_t v) { return v << 16; }
static inline int32_t engres_to_int(engres_fixed_t f) { return f >> 16; }
static inline engres_fixed_t engres_mul(engres_fixed_t a, engres_fixed_t b) {
    return (int32_t)(((int64_t)a * b) >> 16);
}
typedef int fixed_t;

static inline fixed_t fp_mul(fixed_t a, fixed_t b) {
    return (a * b) >> 16;
}

static inline fixed_t fp_add(fixed_t a, fixed_t b) {
    return a + b;
}

#include <stdint.h>

typedef struct {
    int64_t value;
    uint32_t unit;
} engres_t;

engres_t engres_add(engres_t a, engres_t b);

#endif

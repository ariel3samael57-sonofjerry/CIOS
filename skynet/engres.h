#ifndef SKYNET_ENGRES_H
#define SKYNET_ENGRES_H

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

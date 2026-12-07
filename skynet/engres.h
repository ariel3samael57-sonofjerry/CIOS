#ifndef SKYNET_ENGRES_H
#define SKYNET_ENGRES_H

typedef int fixed_t;

static inline fixed_t fp_mul(fixed_t a, fixed_t b) {
    return (a * b) >> 16;
}

static inline fixed_t fp_add(fixed_t a, fixed_t b) {
    return a + b;
}

#endif

/* Range-checked integer primitive */
#ifndef CIOS_RANGE_INT_H
#define CIOS_RANGE_INT_H

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t value;
    int64_t min;
    int64_t max;
} range_int_t;

static inline bool range_int_set(range_int_t *r, int64_t v) {
    if (v < r->min || v > r->max) {
        return false;
    }
    r->value = v;
    return true;
}

static inline int64_t range_int_get(const range_int_t *r) {
    return r->value;
}

static inline range_int_t range_int_init(int64_t min, int64_t max, int64_t init) {
    range_int_t r = { .min = min, .max = max, .value = min };
    (void)range_int_set(&r, init);
    return r;
}

#endif /* CIOS_RANGE_INT_H */

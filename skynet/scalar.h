#ifndef SKYNET_SCALAR_H
#define SKYNET_SCALAR_H

typedef struct {
    double value;
    const char *unit;
} scalar_t;

static inline scalar_t scalar_add(scalar_t a, scalar_t b) {
    scalar_t r = {0.0, 0};
    if (a.unit == b.unit) { r.value = a.value + b.value; r.unit = a.unit; }
    return r;
}

#endif

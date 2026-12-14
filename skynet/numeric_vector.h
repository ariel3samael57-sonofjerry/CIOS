#ifndef SKYNET_NUMERIC_VECTOR_H
#define SKYNET_NUMERIC_VECTOR_H

typedef struct {
    double v[4];
    const char *unit;
    double min;
    double max;
} nv_t;

static inline int nv_set(nv_t *n, int i, double val) {
    if (i < 0 || i >= 4 || val < n->min || val > n->max) return 0;
    n->v[i] = val;
    return 1;
}

#endif

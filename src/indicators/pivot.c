void cios_pivot(double h, double l, double c, double *pp, double *s1, double *r1) {
    *pp = (h + l + c) / 3.0;
static inline void pivot_levels(uint64_t h, uint64_t l, uint64_t c,
                                uint64_t *pp, uint64_t *r1, uint64_t *s1) {
    *pp = (h + l + c) / 3;
    *r1 = (2 * *pp) - l;
    *s1 = (2 * *pp) - h;
}

    *r1 = 2.0 * *pp - l;
    *s1 = 2.0 * *pp - h;
}

/* paper kraken pivot levels (testnet only) */
static inline void pivot_levels(double h, double l, double c,
                                double *pp, double *r1, double *s1) {
    *pp = (h + l + c) / 3.0;
    *r1 = 2.0 * *pp - l;
    *s1 = 2.0 * *pp - h;
}
#include <stdint.h>

static inline double pivot_point(double h, double l, double c) {
    return (h + l + c) / 3.0;
}

static inline double r1(double pp, double h, double l) {
    return 2.0 * pp - l;
}

static inline double s1(double pp, double h, double l) {
    return 2.0 * pp - h;
}

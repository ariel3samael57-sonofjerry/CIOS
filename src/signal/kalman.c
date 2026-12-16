#include <stdint.h>

typedef struct {
    double x;
    double p;
    double q;
    double r;
} kalman_t;

static inline void kalman_init(kalman_t *k, double q, double r) {
    k->x = 0.0;
    k->p = 1.0;
    k->q = q;
    k->r = r;
}

static inline double kalman_update(kalman_t *k, double z) {
    k->p += k->q;
    double kg = k->p / (k->p + k->r);
    k->x += kg * (z - k->x);
    k->p *= (1.0 - kg);
    return k->x;
}

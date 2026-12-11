#include <stdint.h>

typedef struct {
    double x;
    double p;
    double q;
    double r;
} kalman_t;

static inline double kalman_update(kalman_t *k, double z) {
    k->p += k->q;
    double y = z - k->x;
    double s = k->p + k->r;
    double k_gain = k->p / s;
    k->x += k_gain * y;
    k->p *= (1.0 - k_gain);
    return k->x;
}

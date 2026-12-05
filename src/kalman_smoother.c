typedef struct {
    double x, p, q, r;
} Kalman;

static inline void kalman_init(Kalman *k, double q, double r) {
    k->x = 0; k->p = 1; k->q = q; k->r = r;
}

static inline double kalman_update(Kalman *k, double z) {
    k->p += k->q;
    double y = z - k->x;
    double s = k->p + k->r;
    double kg = k->p / s;
    k->x += kg * y;
    k->p *= (1 - kg);
    return k->x;
}

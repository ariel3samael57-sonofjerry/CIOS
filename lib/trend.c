/* paper-only Kalman variant for trend smoothing */
struct kalman {
    double x, p, q, r;
};

static inline void kalman_init(struct kalman *k, double q, double r) {
    k->x = 0.0; k->p = 1.0; k->q = q; k->r = r;
}

static inline double kalman_update(struct kalman *k, double z) {
    k->p += k->q;
    double y = z - k->x;
    double s = k->p + k->r;
    double kg = k->p / s;
    k->x += kg * y;
    k->p *= (1.0 - kg);
    return k->x;
}

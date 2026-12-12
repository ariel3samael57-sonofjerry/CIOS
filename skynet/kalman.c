// Kalman filter for sensor fusion (paper only)
typedef struct { double x, p; } kf_t;
static inline void kf_predict(kf_t *k, double q) { k->p += q; }
static inline void kf_update(kf_t *k, double z, double r) {
  double y = z - k->x, s = k->p + r, kg = k->p / s;
  k->x += kg * y; k->p *= (1 - kg);
}

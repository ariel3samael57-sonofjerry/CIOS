// paper only; freestanding C11
typedef struct { double x, P; } kf_t;
static inline void kf_update(kf_t *s, double z, double Q, double R) {
  double y = z - s->x; double S = s->P + R; double K = s->P / S;
  s->x += K * y; s->P = (1 - K) * s->P + Q;
}


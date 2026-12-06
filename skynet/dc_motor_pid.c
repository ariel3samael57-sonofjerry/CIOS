typedef struct { double kp,ki,kd,prev,integ; } pid_t;
static inline double pid_step(pid_t *p, double sp, double m, double dt) {
  double e = sp - m;
  p->integ += e * dt;
  double d = (e - p->prev) / dt;
  p->prev = e;
  return p->kp*e + p->ki*p->integ + p->kd*d;
}

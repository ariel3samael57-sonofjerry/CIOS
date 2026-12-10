typedef struct { double kp,ki,kd,prev,integ; } pid_t;
static double pid_step(pid_t *p, double e, double dt) {
    p->integ += e * dt;
    double d = (e - p->prev) / dt;
    double o = p->kp*e + p->ki*p->integ + p->kd*d;
    p->prev = e;
    return o;
}

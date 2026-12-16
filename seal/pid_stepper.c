typedef struct {
    double kp, ki, kd, prev_err, integ;
} pid_t;

static double pid_step(pid_t *p, double err, double dt) {
    p->integ += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integ + p->kd * deriv;
}

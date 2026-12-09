/* ENGRES: Simple PID controller simulator (paper only) */
struct pid {
    double kp, ki, kd, prev_err, integ;
};

static double pid_step(struct pid *p, double sp, double pv, double dt) {
    double err = sp - pv;
    p->integ += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integ + p->kd * deriv;
}

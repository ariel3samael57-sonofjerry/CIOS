typedef struct {
    double kp, ki, kd;
    double integral, prev_error;
} pid_t;

static double pid_step(pid_t *p, double sp, double meas, double dt) {
    double err = sp - meas;
    p->integral += err * dt;
    double deriv = (err - p->prev_error) / dt;
    p->prev_error = err;
    return p->kp * err + p->ki * p->integral + p->kd * deriv;
}

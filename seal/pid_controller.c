typedef struct {
    double kp, ki, kd;
    double integral;
    double prev_error;
    double i_max;
} pid_t;

static double clamp(double v, double lo, double hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

double pid_update(pid_t *p, double err, double dt) {
    p->integral += err * dt;
    p->integral = clamp(p->integral, -p->i_max, p->i_max);
    double deriv = (err - p->prev_error) / dt;
    double out = p->kp * err + p->ki * p->integral + p->kd * deriv;
    p->prev_error = err;
    return out;
}

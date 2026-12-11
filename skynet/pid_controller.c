typedef struct { double kp,ki,kd,prev,integ; } pid_t;
static double pid_step(pid_t *p, double e, double dt) {
typedef struct {
    double kp, ki, kd;
    double integral, prev_error;
} pid_t;

static inline double pid_step(pid_t *p, double setpoint, double measured, double dt) {
    double error = setpoint - measured;
    p->integral += error * dt;
    double deriv = (error - p->prev_error) / dt;
    p->prev_error = error;
    return p->kp * error + p->ki * p->integral + p->kd * deriv;
}

    p->integ += e * dt;
    double d = (e - p->prev) / dt;
    double o = p->kp*e + p->ki*p->integ + p->kd*d;
    p->prev = e;
    return o;
}

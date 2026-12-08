typedef struct {
    double kp, ki, kd, prev_err, integral;
} PID;

static inline double pid_step(PID *p, double setpoint, double measured, double dt) {
    double err = setpoint - measured;
    p->integral += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integral + p->kd * deriv;
}

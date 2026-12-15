typedef struct {
    double kp, ki, kd, prev_err, integral;
} PID;

typedef struct {
    double kp, ki, kd;
    double prev_error;
    double integral;
} pid_t;

static inline void pid_init(pid_t *p, double kp, double ki, double kd) {
    p->kp = kp; p->ki = ki; p->kd = kd;
    p->prev_error = 0.0; p->integral = 0.0;
}

static inline double pid_update(pid_t *p, double error, double dt) {
    p->integral += error * dt;
    double deriv = (error - p->prev_error) / dt;
    double out = p->kp * error + p->ki * p->integral + p->kd * deriv;
    p->prev_error = error;
    return out;
}

static inline double pid_step(PID *p, double setpoint, double measured, double dt) {
    double err = setpoint - measured;
    p->integral += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integral + p->kd * deriv;
}

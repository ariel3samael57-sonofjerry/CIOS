typedef struct {
    double kp, ki, kd, i_max;
    double i, prev_e;
} PID;

double pid_step(PID *p, double e, double dt) {
    p->i += e * dt;
    if (p->i > p->i_max) p->i = p->i_max;
    if (p->i < -p->i_max) p->i = -p->i_max;
    double d = (e - p->prev_e) / dt;
    double out = p->kp * e + p->ki * p->i + p->kd * d;
    p->prev_e = e;
    return out;
}

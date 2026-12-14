#include <stdint.h>

struct pid {
    double kp, ki, kd;
    double integral;
    double prev_err;
};

static double pid_update(struct pid *p, double err, double dt) {
    p->integral += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integral + p->kd * deriv;
}
typedef struct { double kp,ki,kd,prev,integ; } pid_t;
static double pid_step(pid_t *p, double e, double dt) {
    p->integ += e * dt;
    double d = (e - p->prev) / dt;
    double o = p->kp*e + p->ki*p->integ + p->kd*d;
    p->prev = e;
    return o;
}

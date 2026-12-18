typedef struct {
    double kp, ki, kd;
    double integral, prev_error;
} pid_t;

static double pid_update(pid_t *p, double setpoint, double measured, double dt) {
    double error = setpoint - measured;
    p->integral += error * dt;
    double derivative = (error - p->prev_error) / dt;
    p->prev_error = error;
    return p->kp * error + p->ki * p->integral + p->kd * derivative;
}
#include <stdio.h>

typedef struct { double kp, ki, kd, prev_err, integ; } PID;

double pid_step(PID *p, double sp, double pv, double dt) {
    double err = sp - pv;
    p->integ += err * dt;
    double deriv = (err - p->prev_err) / dt;
    p->prev_err = err;
    return p->kp * err + p->ki * p->integ + p->kd * deriv;
}

int main(void) {
    PID p = {1.0, 0.1, 0.01, 0.0, 0.0};
    double out = pid_step(&p, 10.0, 0.0, 0.1);
    printf("%f\n", out);
    return 0;
}

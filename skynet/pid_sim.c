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

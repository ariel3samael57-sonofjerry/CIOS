#include <stdint.h>

typedef struct {
    double kp, ki, kd;
    double integral, prev_error;
} pid_t;

static double pid_step(pid_t *p, double setpoint, double measured, double dt) {
    double error = setpoint - measured;
    p->integral += error * dt;
    double deriv = (error - p->prev_error) / dt;
    p->prev_error = error;
    return p->kp * error + p->ki * p->integral + p->kd * deriv;
}

int main(void) {
    pid_t pid = {1.0, 0.1, 0.01, 0.0, 0.0};
    double out = pid_step(&pid, 10.0, 0.0, 0.1);
    (void)out;
    return 0;
}

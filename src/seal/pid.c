#include "src/seal/pid.h"
#include <math.h>

void pid_init(pid_t *p, double kp, double ki, double kd) {
    if (!p) return;
    p->kp = kp;
    p->ki = ki;
    p->kd = kd;
    p->integral = 0.0;
    p->prev_error = 0.0;
}

double pid_update(pid_t *p, double error, double dt) {
    if (!p || dt <= 0.0) return 0.0;

    p->integral += error * dt;

    /* Anti-windup: clamp integral to prevent saturation */
    if (p->integral > 100.0) p->integral = 100.0;
    if (p->integral < -100.0) p->integral = -100.0;

    double derivative = (error - p->prev_error) / dt;
    p->prev_error = error;

    return p->kp * error + p->ki * p->integral + p->kd * derivative;
}

void pid_reset(pid_t *p) {
    if (!p) return;
    p->integral = 0.0;
    p->prev_error = 0.0;
}

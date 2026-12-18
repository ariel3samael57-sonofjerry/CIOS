#ifndef SEAL_PID_H
#define SEAL_PID_H

typedef struct {
    double kp;
    double ki;
    double kd;
    double integral;
    double prev_error;
} pid_t;

void pid_init(pid_t *p, double kp, double ki, double kd);
double pid_update(pid_t *p, double error, double dt);
void pid_reset(pid_t *p);

#endif

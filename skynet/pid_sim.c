/* PID controller implementation for Skynet simulation.
 * No external dependencies; pure C11 compatible.
 */

#include <stddef.h>

typedef struct {
    double kp;
    double ki;
    double kd;
    double setpoint;
    double integral;
    double prev_error;
    double output_min;
    double output_max;
} pid_controller_t;

/* Initialize a PID controller instance. */
static inline void pid_init(pid_controller_t *pid,
                            double kp, double ki, double kd,
                            double setpoint,
                            double output_min, double output_max)
{
    pid->kp = kp;
    pid->ki = ki;
    pid->kd = kd;
    pid->setpoint = setpoint;
    pid->integral = 0.0;
    pid->prev_error = 0.0;
    pid->output_min = output_min;
    pid->output_max = output_max;
}

/* Clamp a value between min and max. */
static inline double clamp(double v, double min, double max)
{
    return v < min ? min : (v > max ? max : v);
}

/* Perform one PID update step.
 * measurement: current process variable.
 * dt: time step (seconds), must be > 0.
 * Returns the control output, also updates internal state.
 */
static inline double pid_update(pid_controller_t *pid,
                                double measurement,
                                double dt)
{
    if (dt <= 0.0) {
        return 0.0;
    }

    double error = pid->setpoint - measurement;
    pid->integral += error * dt;
    double derivative = (error - pid->prev_error) / dt;

    double output = pid->kp * error
                  + pid->ki * pid->integral
                  + pid->kd * derivative;
    output = clamp(output, pid->output_min, pid->output_max);

    pid->prev_error = error;
    return output;
}

/* Simple simulation loop.
 * pid: configured controller (must be initialized).
 * steps: number of simulation steps.
 * dt: time step size.
 * process: function that models the plant; receives control input and dt,
 *          returns new measurement.
 * outputs: buffer to store control outputs; must have at least 'steps' entries.
 * Returns final measurement after simulation.
 */
static inline double pid_simulate(pid_controller_t *pid,
                                  size_t steps,
                                  double dt,
                                  double (*process)(double input, double dt),
                                  double *outputs)
{
    double measurement = 0.0; /* assume start at zero */
    for (size_t i = 0; i < steps; ++i) {
        double ctrl = pid_update(pid, measurement, dt);
        if (outputs) {
            outputs[i] = ctrl;
        }
        measurement = process(ctrl, dt);
    }
    return measurement;
}
/* End of PID simulation module */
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

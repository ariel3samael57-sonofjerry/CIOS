#ifndef SEAL_ODE_STEPPER_H
#define SEAL_ODE_STEPPER_H

#include <stdint.h>

// Define the structure for an ODE stepper
typedef struct {
    double (*f)(double t, const double *y);
    double h;
} ode_stepper_t;

// Initialize the ODE stepper
void ode_stepper_init(ode_stepper_t *stepper, double (*f)(double t, const double *y), double h);

// Perform a single step of the ODE
void ode_stepper_step(ode_stepper_t *stepper, double *y, double t);

#endif // SEAL_ODE_STEPPER_H

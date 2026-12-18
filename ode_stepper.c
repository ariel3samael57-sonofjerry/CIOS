/* Simple ODE Euler stepper.
 * Time is expressed in seconds (s). The step size dt is also in seconds.
 * The derivative function f should compute dy/dt given current time t and state y.
 */
typedef void (*ode_deriv_func)(double t_seconds, const double *y, double *dy);

/* Perform one Euler integration step.
 * Parameters:
 *   f   - derivative function
 *   t   - current time in seconds
 *   y   - pointer to current state vector (length n)
 *   y_out - pointer to output state vector (length n)
 *   dt  - time step in seconds
 *   n   - dimension of the state vector
 */
void ode_euler_step(ode_deriv_func f, double t, const double *y,
                    double *y_out, double dt, unsigned int n)
{
    double dy[n];
    /* Compute derivative at current state */
    f(t, y, dy);
    /* Update state */
    for (unsigned int i = 0; i < n; ++i) {
        y_out[i] = y[i] + dt * dy[i];
    }
}


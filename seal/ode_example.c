// Simple ODE integrator example for simulators (Euler method)
// Freestanding C11, no libc dependencies.
// Provides a generic integrator and a sample ODE: dy/dt = -y.

// Function type for ODE: dy/dt = f(t, y)
typedef double (*ode_func_t)(double t, double y);

// Perform a single Euler step.
static inline double euler_step(ode_func_t f, double t, double y, double dt) {
    return y + dt * f(t, y);
}

// Integrate from t0 to t0 + steps*dt using Euler method.
// Returns the final y value.
double ode_integrate_euler(ode_func_t f, double y0, double t0, double dt, int steps) {
    double y = y0;
    double t = t0;
    for (int i = 0; i < steps; ++i) {
        y = euler_step(f, t, y, dt);
        t += dt;
    }
    return y;
}

// Sample ODE: dy/dt = -y
static double sample_ode(double t, double y) {
    (void)t; // unused
    return -y;
}

// Example usage (to be called by simulator harness):
// Integrate dy/dt = -y from y(0)=1 over 1 second with dt=0.01.
// Expected result ~ exp(-1) ≈ 0.3679.
double example_result(void) {
    const double y0 = 1.0;
    const double t0 = 0.0;
    const double dt = 0.01;
    const int steps = 100;
    return ode_integrate_euler(sample_ode, y0, t0, dt, steps);
}


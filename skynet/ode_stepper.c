#include <stdint.h>

static double ode_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

double ode_step_control(double y0, double (*f)(double), double t0, double t1, double tol) {
    double dt = (t1 - t0) * 0.5;
    double y = y0;
    double t = t0;
    while (t < t1) {
        double dydt = f(t);
        double ynew = ode_step(y, dydt, dt);
        if (dt < tol) break;
        dt *= 0.5;
        y = ynew;
        t += dt;
    }
    return y;
}

/* skynet simple ODE stepper (euler, freestanding C11) */
void skynet_ode_euler(double *y, const double *dy, double dt, int n) {
    for (int i = 0; i < n; i++) {
        y[i] += dt * dy[i];
    }
}
#include <math.h>
static double ode_step(double (*f)(double,double), double y, double t, double *h) {
  double k1 = f(t,y);
  double y1 = y + *h * k1;
  double k2 = f(t+*h,y1);
  double err = fabs(*h*(k2-k1)/2);
  if (err > 1e-6) { *h *= 0.5; return y; }
  if (err < 1e-8) *h *= 2.0;
  return y1;
}
#include <stdint.h>

/* simple ODE stepper stub for Skynet simulation */
void skynet_ode_euler_step(double *y, double dt, uint32_t n) {
    (void)y;
    (void)dt;
    (void)n;
}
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

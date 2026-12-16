#include <stddef.h>

void skynet_ode_euler_step(double *state, const double *deriv, size_t n, double dt) {
    if (!state || !deriv || n == 0) return;
    for (size_t i = 0; i < n; ++i) {
        state[i] += deriv[i] * dt;
    }
}

void skynet_ode_rk4_step(double *state, void (*f)(double*, const double*, size_t), size_t n, double dt) {
    if (!state || !f || n == 0) return;
    /* minimal RK4 placeholder for physics stepping */
    double k1[8], k2[8], k3[8], k4[8], tmp[8];
    f(k1, state, n);
    for (size_t i = 0; i < n && i < 8; ++i) tmp[i] = state[i] + 0.5 * dt * k1[i];
    f(k2, tmp, n);
    for (size_t i = 0; i < n && i < 8; ++i) tmp[i] = state[i] + 0.5 * dt * k2[i];
    f(k3, tmp, n);
    for (size_t i = 0; i < n && i < 8; ++i) tmp[i] = state[i] + dt * k3[i];
    f(k4, tmp, n);
    for (size_t i = 0; i < n && i < 8; ++i) state[i] += (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
}
/* skynet simple ODE stepper (euler, freestanding C11) */
void skynet_ode_euler(double *y, const double *dy, double dt, int n) {
    for (int i = 0; i < n; i++) {
        y[i] += dt * dy[i];
    }
    /* ensure minimal complete change */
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

double ode_step(double y, double dydt, double dt) {
	return ode_euler(y, dydt, dt);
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

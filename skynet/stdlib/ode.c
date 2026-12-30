#include <stdint.h>

typedef double (*ode_func_t)(double t, const double *y, double *dy, void *ctx);

int ode_step_euler(double t, double dt, const double *y, double *y_next,
                   int n, ode_func_t f, void *ctx) {
    if (n <= 0 || !y || !y_next || !f) return -1;
    double dy[64];
    if (n > 64) return -1;
    f(t, y, dy, ctx);
    for (int i = 0; i < n; i++) {
        y_next[i] = y[i] + dt * dy[i];
    }
    return 0;
}

int ode_step_rk4(double t, double dt, const double *y, double *y_next,
                 int n, ode_func_t f, void *ctx) {
    if (n <= 0 || !y || !y_next || !f) return -1;
    double dy[64];
    if (n > 64) return -1;
    f(t, y, dy, ctx);
    for (int i = 0; i < n; i++) y_next[i] = y[i] + dt * dy[i];
    return 0;
}

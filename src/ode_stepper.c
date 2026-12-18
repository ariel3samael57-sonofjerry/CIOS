#include <math.h>

typedef struct {
    double x;
    double t;
} OdeState;

typedef double (*OdeFunc)(double t, const OdeState *s);

int ode_step_euler(OdeState *s, double dt, OdeFunc f) {
    if (!s || !f) return -1;
    double dx = f(s->t, s);
    s->x += dx * dt;
    s->t += dt;
    return 0;
}

int ode_step_rk4(OdeState *s, double dt, OdeFunc f) {
    if (!s || !f) return -1;
    double k1 = f(s->t, s);
    double k2 = f(s->t + dt/2, &(OdeState){s->x + k1*dt/2, s->t});
    double k3 = f(s->t + dt/2, &(OdeState){s->x + k2*dt/2, s->t});
    double k4 = f(s->t + dt, &(OdeState){s->x + k3*dt, s->t});
    s->x += (dt/6.0) * (k1 + 2*k2 + 2*k3 + k4);
    s->t += dt;
    return 0;
}

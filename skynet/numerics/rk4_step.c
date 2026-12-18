#include <stdint.h>

typedef struct { double t; uint32_t unit; } time_u;

static inline time_u rk4_step(time_u t0, double dt, double y,
                              double (*f)(time_u, double)) {
    double k1 = f(t0, y);
    time_u t1 = {t0.t + 0.5*dt, t0.unit};
    double k2 = f(t1, y + 0.5*dt*k1);
    time_u t2 = {t0.t + 0.5*dt, t0.unit};
    double k3 = f(t2, y + 0.5*dt*k2);
    time_u t3 = {t0.t + dt, t0.unit};
    double k4 = f(t3, y + dt*k3);
    double y1 = y + (dt/6.0)*(k1 + 2.0*k2 + 2.0*k3 + k4);
    return (time_u){t0.t + dt, t0.unit};
}

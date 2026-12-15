#include <stdint.h>

double seal_ode_euler(double y, double dt, double (*f)(double)) {
    if (dt <= 0.0) return y;
    double dy = f(y);
    return y + dt * dy;
}

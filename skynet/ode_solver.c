#include <stddef.h>

double ode_euler(double y, double dt, double (*f)(double, double)) {
    if (!f) return y;
    return y + dt * f(0.0, y);
}

#include <stdint.h>

double cios_ode_euler_step(double y, double f, double dt) {
    return y + f * dt;
}

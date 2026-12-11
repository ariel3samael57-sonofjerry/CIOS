#include <stdint.h>

double skynet_ode_euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

#include <stdint.h>

/* simple ODE solver stub for physics sims */
double skynet_ode_euler(double y, double dydt, double dt) {
    return y + dydt * dt;
}

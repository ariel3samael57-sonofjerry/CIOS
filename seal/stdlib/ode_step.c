double ode_euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}
#include <seal/types.h>

seal_f64 seal_ode_euler_step(seal_f64 y, seal_f64 dydt, seal_f64 dt) {
    return y + dydt * dt;
}

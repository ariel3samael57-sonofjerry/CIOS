#include <stdint.h>

static double euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

int ode_test_harness(void) {
    double y = 1.0;
    double dt = 0.1;
    for (int i = 0; i < 10; i++) {
        double dydt = -y;
        y = euler_step(y, dydt, dt);
    }
    return (y > 0.3 && y < 0.4) ? 0 : 1;
}

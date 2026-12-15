#include <stdint.h>

double skynet_integrator_step(double pos, double vel, double acc, double dt) {
    if (dt <= 0.0) return pos;
    double v_half = vel + 0.5 * acc * dt;
    return pos + v_half * dt;
}

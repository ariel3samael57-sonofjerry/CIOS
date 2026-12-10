#include <stdint.h>

double engres_ode_euler(double y, double f, double dt) {
    return y + f * dt;
}

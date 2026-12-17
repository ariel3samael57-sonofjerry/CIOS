#include <stdint.h>

double euler_step(double y, double dydt, double dt) {
    return y + dydt * dt;
}

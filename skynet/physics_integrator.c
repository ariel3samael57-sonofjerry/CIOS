void integrate(float *pos, float *vel, float acc, float dt) {
    *vel += acc * dt;
    *pos += *vel * dt;
}
#include <stdint.h>

double euler_step(double pos, double vel, double acc, double dt) {
    return pos + vel * dt + 0.5 * acc * dt * dt;
}

int main(void) {
    return (int)euler_step(0.0, 1.0, 0.0, 0.1);
}

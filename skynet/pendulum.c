#include <math.h>

double pendulum_step(double theta, double omega, double dt, double g, double l) {
    double alpha = - (g / l) * sin(theta);
    omega += alpha * dt;
    theta += omega * dt;
    return theta;
}

int main(void) {
    double theta = 0.1;
    double omega = 0.0;
    double dt = 0.01;
    for (int i = 0; i < 100; i++) {
        theta = pendulum_step(theta, omega, dt, 9.81, 1.0);
    }
    return (int)(theta * 1000);
}
#include <stdint.h>

typedef int64_t fixed;
#define FP(x) ((fixed)((x) * 65536LL))
#define TO_INT(x) ((int32_t)((x) >> 16))

fixed pendulum_step(fixed theta, fixed omega, fixed dt, fixed g, fixed l) {
    fixed alpha = - (g * theta) / l;
    omega += alpha * dt;
    theta += omega * dt;
    return theta;
}

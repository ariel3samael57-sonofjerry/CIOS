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

#include <stdint.h>

double seal_simulation_pid(double sp, double pv, double kp, double ki, double kd, double *i, double *prev) {
    double err = sp - pv;
    *i += err;
    double d = err - *prev;
    *prev = err;
    return kp * err + ki * (*i) + kd * d;
}

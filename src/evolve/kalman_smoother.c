#include <stdint.h>

static double _x = 0.0;
static double _p = 1.0;

double kalman_update(double z, double q, double r) {
    _p += q;
    double k = _p / (_p + r);
    _x += k * (z - _x);
    _p *= (1.0 - k);
    return _x;
}

double evolve_signal_smooth(double raw) {
    return kalman_update(raw, 0.001, 0.1);
}

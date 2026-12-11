#include <stdint.h>

static double _x = 0.0;
static double _p = 1.0;

double krakenbot_kalman_size(double obs, double q, double r) {
    _p = _p + q;
    double k = _p / (_p + r);
    _x = _x + k * (obs - _x);
    _p = (1.0 - k) * _p;
    if (_x < 0.0) _x = 0.0;
    if (_x > 1.0) _x = 1.0;
    return _x;
}

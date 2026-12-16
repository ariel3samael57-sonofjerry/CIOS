#include <stdint.h>

static double rc_step(double x, double y, double a) {
    return y + a * (x - y);
}

double skynet_numerics_rc_lowpass(double in, double cutoff, double dt) {
    double a = dt / (dt + 1.0 / (6.283185307179586 * cutoff));
    static double y = 0.0;
    y = rc_step(in, y, a);
    return y;
}

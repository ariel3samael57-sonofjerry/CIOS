#include <stdint.h>

double rc_lowpass(double vin, double vout, double dt, double rc) {
    double alpha = dt / (rc + dt);
    return vout + alpha * (vin - vout);
}

int main(void) {
    double v = 0.0;
    for (int i = 0; i < 8; i++) v = rc_lowpass(1.0, v, 0.1, 1.0);
    return (int)(v * 1000);
}

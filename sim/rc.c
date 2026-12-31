#include <stdio.h>
#include <math.h>

double rc_voltage(double r, double c, double v0, double t) {
    return v0 * exp(-t / (r * c));
}

int main(void) {
    double r = 1000.0;
    double c = 1e-6;
    double v0 = 5.0;
    double t = 0.001;

    double v = rc_voltage(r, c, v0, t);
    printf("%.6f\n", v);

    if (v < 4.999999 || v > 5.000001) {
        return 1;
    }

    return 0;
}

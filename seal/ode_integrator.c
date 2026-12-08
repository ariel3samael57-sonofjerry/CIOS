#include <math.h>

static double f(double t, double y) { return -y; }

void ode_step(double *t, double *y, double *h) {
    double k1 = f(*t, *y);
    double k2 = f(*t + *h, *y + *h * k1);
    double y2 = *y + *h * k2;
    double err = fabs(*y + *h * k1 - y2);
    if (err < 1e-6) {
        *y = y2;
        *t += *h;
    }
    *h *= (err < 1e-8 ? 1.5 : 0.5);
    if (*h > 0.1) *h = 0.1;
    if (*h < 1e-6) *h = 1e-6;
}

#include <stdint.h>

static double periodogram(const double *x, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        double re = 0.0, im = 0.0;
        for (int k = 0; k < n; k++) {
            double ang = 6.283185307179586 * k * i / n;
            re += x[k] * __builtin_cos(ang);
            im -= x[k] * __builtin_sin(ang);
        }
        sum += re*re + im*im;
    }
    return sum / n;
}

double spectral_density(const double *series, int len) {
    if (len < 2) return 0.0;
    return periodogram(series, len);
}

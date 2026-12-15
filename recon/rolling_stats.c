#include <stddef.h>

double recon_rolling_mean(const double *buf, size_t len) {
    if (!buf || !len) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < len; i++) s += buf[i];
    return s / (double)len;
}

double recon_rolling_var(const double *buf, size_t len, double mean) {
    if (!buf || len < 2) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < len; i++) {
        double d = buf[i] - mean;
        s += d * d;
    }
    return s / (double)(len - 1);
}

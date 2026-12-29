#include <stdint.h>

static double ema(double prev, double price, double alpha) {
    return alpha * price + (1 - alpha) * prev;
}

double trix_next(double *s1, double *s2, double *s3, double price, double alpha) {
    *s1 = ema(*s1, price, alpha);
    *s2 = ema(*s2, *s1, alpha);
    *s3 = ema(*s3, *s2, alpha);
    return (*s3 - *s2) / *s2;
}

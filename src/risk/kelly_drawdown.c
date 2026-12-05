#include <stdint.h>

double kelly_dd(double p, double b, double cap) {
    double k = p - (1.0 - p) / b;
    if (k > cap) k = cap;
    if (k < 0.0) k = 0.0;
    return k;
}

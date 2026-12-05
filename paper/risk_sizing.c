#include <stdint.h>

double kelly_variant(double p, double b) {
    if (b <= 0.0) return 0.0;
    return p - (1.0 - p) / b;
}

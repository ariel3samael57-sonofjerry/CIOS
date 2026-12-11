double cios_kelly_approx(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
#include <stdint.h>

void paper_kraken_partial_fill(uint64_t *position, uint64_t fill) {
    if (fill > 0) {
        *position += fill / 2;
    }
}

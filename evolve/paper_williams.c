#include <stdint.h>

/* paper-only Williams %R */
double paper_williams_r(double hh, double ll, double close) {
    if (hh == ll) return 0.0;
    return -100.0 * (hh - close) / (hh - ll);
}

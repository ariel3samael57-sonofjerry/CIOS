#include <stdint.h>
double partial_fill(double req, double avail, double px) {
    if (req <= avail) return req * px;
    double fill = avail * px;
    double slip = fill * 0.0005;
    return fill - slip;
}

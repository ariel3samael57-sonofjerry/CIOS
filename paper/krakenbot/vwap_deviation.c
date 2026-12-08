#include <stdint.h>

static double vwap_dev(double p, double v) {
    if (v == 0.0) return 0.0;
    return (p - v) / v;
}

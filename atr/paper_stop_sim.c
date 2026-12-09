#include <stdint.h>

static double sar = 0.0;
static double ep = 0.0;
static double af = 0.02;

double psar_trail(double high, double low, int is_long) {
    if (sar == 0.0) { sar = low; ep = high; }
    sar = sar + af * (ep - sar);
    if (is_long && high > ep) ep = high;
    return sar;
}

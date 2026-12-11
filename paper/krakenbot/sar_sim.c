#include <stdint.h>

double parabolic_sar_trail(double high, double low, double prev_sar, double af, double ep) {
    double sar = prev_sar + af * (ep - prev_sar);
    if (sar > high) sar = high;
    if (sar < low) sar = low;
    return sar;
}

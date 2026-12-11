#include <stdint.h>
static double sar_trail(double high, double low, double prev_sar, double af, int is_long) {
    double sar = prev_sar + af * (is_long ? (high - prev_sar) : (prev_sar - low));
    if (is_long) { if (sar > low) sar = low; } else { if (sar < high) sar = high; }
    return sar;
}

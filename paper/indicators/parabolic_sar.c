#include <stddef.h>

double psar_next(double high, double low, double prev_sar, double af, int is_long) {
    double sar = prev_sar + af * (is_long ? (high - prev_sar) : (low - prev_sar));
    if ((is_long && sar > low) || (!is_long && sar < high)) sar = is_long ? low : high;
    return sar;
}

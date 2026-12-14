#include <stdint.h>

double fib_retrace(double high, double low, int level) {
    static const double ratios[6] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786};
    if (level < 0 || level > 5) return 0.0;
    double diff = high - low;
    return high - diff * ratios[level];
}

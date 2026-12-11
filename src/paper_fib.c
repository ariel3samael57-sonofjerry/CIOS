#include <stdint.h>

double fib_retrace(double high, double low, uint8_t pct) {
    double range = high - low;
    if (pct == 0) return high;
    if (pct == 100) return low;
    if (pct == 236) return high - range * 0.236;
    if (pct == 382) return high - range * 0.382;
    if (pct == 618) return high - range * 0.618;
    return high - range * 0.5;
}

#include <stdint.h>
static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
/* paper-only Fibonacci retracement for exit logic */
double kraken_fib_retrace(double high, double low, uint8_t pct) {
    double range = high - low;
    if (range <= 0.0) return low;
    switch (pct) {
    case 236: return high - range * 0.236;
    case 382: return high - range * 0.382;
    case 500: return high - range * 0.5;
    case 618: return high - range * 0.618;
    default:  return low;
    }
}

void paper_fib_report(double high, double low, double *out) {
    double diff = high - low;
    for (int i = 0; i < 7; i++) out[i] = high - diff * fib_levels[i];
}

#include <stdint.h>

double kraken_fib_retrace(double high, double low, double ratio) {
    if (high <= low || ratio < 0.0 || ratio > 1.0) return 0.0;
    return high - (high - low) * ratio;
}

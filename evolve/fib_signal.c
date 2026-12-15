#include <stdint.h>

double fib_retracement(double high, double low, double ratio) {
    if (high <= low || ratio <= 0.0 || ratio >= 1.0) return 0.0;
    return high - (high - low) * ratio;
}

int fib_signal(double price, double high, double low) {
    return (price <= fib_retracement(high, low, 0.618)) ? 1 : 0;
}

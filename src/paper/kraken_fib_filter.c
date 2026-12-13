#include <stdbool.h>

static inline bool fib_retrace_filter(double high, double low, double close) {
    double range = high - low;
    if (range <= 0.0) return false;
    double retr = (high - close) / range;
    return (retr >= 0.382 && retr <= 0.618);
}

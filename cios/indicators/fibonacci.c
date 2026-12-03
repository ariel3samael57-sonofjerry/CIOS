#include <stdint.h>

typedef struct {
    double levels[5];
} FibLevels;

void fib_retracement(double high, double low, FibLevels *out) {
    double range = high - low;
    out->levels[0] = high;
    out->levels[1] = high - 0.236 * range;
    out->levels[2] = high - 0.382 * range;
    out->levels[3] = high - 0.500 * range;
    out->levels[4] = high - 0.618 * range;
}

double fib_project(double high, double low, double entry, int direction) {
    double range = high - low;
    if (direction > 0) {
        return entry + 0.618 * range;
    } else if (direction < 0) {
        return entry - 0.618 * range;
    }
    return entry;
}

int fib_is_support(double price, const FibLevels *levels) {
    for (int i = 0; i < 5; i++) {
        if (price <= levels->levels[i] && price >= levels->levels[i] - 0.001) return 1;
    }
    return 0;
}

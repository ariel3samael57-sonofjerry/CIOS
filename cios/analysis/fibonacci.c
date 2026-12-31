#include <stdint.h>

typedef struct {
    double levels[5];
} fib_levels_t;

fib_levels_t fib_compute(double high, double low) {
    fib_levels_t out;
    double range = high - low;
    out.levels[0] = high - range * 0.236;
    out.levels[1] = high - range * 0.382;
    out.levels[2] = high - range * 0.5;
    out.levels[3] = high - range * 0.618;
    out.levels[4] = high - range * 0.786;
    return out;
}

int fib_is_support(double price, const fib_levels_t *levels, double tolerance) {
    for (int i = 0; i < 5; i++) {
        double diff = price - levels->levels[i];
        if (diff < 0) diff = -diff;
        if (diff <= tolerance) return 1;
    }
    return 0;
}

int fib_is_resistance(double price, const fib_levels_t *levels, double tolerance) {
    for (int i = 0; i < 5; i++) {
        double diff = levels->levels[i] - price;
        if (diff < 0) diff = -diff;
        if (diff <= tolerance) return 1;
    }
    return 0;
}

void fib_print(const fib_levels_t *levels) {
    for (int i = 0; i < 5; i++) {
        /* Paper-only output */
        (void)levels->levels[i];
    }
}

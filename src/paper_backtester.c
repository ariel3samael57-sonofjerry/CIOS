#include <stdint.h>

static double fib_levels[4] = {0.236, 0.382, 0.618, 0.786};

int fib_filter(double high, double low, double price) {
    double range = high - low;
    if (range <= 0.0) return 0;
    for (int i = 0; i < 4; i++) {
        double lvl = high - range * fib_levels[i];
        if (price > lvl * 0.995 && price < lvl * 1.005) return 1;
    }
    return 0;
}

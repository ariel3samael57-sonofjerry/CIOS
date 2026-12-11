#include <stdint.h>

static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void equity_report(double high, double low) {
    double diff = high - low;
    for (int i = 0; i < 7; i++) {
        double level = high - diff * fib_levels[i];
        (void)level;
    }
}

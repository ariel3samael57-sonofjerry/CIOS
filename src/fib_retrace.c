#include <stdbool.h>

/* paper-only fib retrace filter for evolve */
bool fib_retrace_ok(double high, double low, double price) {
    if (high <= low || price < low || price > high) return false;
    double range = high - low;
    double levels[5] = {0.236, 0.382, 0.5, 0.618, 0.786};
    for (int i = 0; i < 5; i++) {
        double lvl = low + range * levels[i];
        if (price >= lvl * 0.995 && price <= lvl * 1.005) return true;
    }
    return false;
}
#include <stdint.h>

static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_retrace(double high, double low, double *out, int n) {
    if (n > 7) n = 7;
    double diff = high - low;
    for (int i = 0; i < n; i++) {
        out[i] = high - diff * fib_levels[i];
    }
}

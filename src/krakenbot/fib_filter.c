#include <stdbool.h>

static bool is_paper_mode(void) { return true; }

bool fib_retrace_filter(double price, double high, double low) {
    if (!is_paper_mode()) return false;
    double levels[] = {0.236, 0.382, 0.5, 0.618, 0.786};
    double range = high - low;
    for (int i = 0; i < 5; i++) {
        if (price >= low + range * levels[i] - 0.001 &&
            price <= low + range * levels[i] + 0.001) return true;
    }
    return false;
}

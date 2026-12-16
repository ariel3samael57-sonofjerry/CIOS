#include <stdbool.h>

static bool max_drawdown_guard(double peak, double current, double limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - current) / peak;
    return dd <= limit;
}

int main(void) {
    if (!max_drawdown_guard(100.0, 95.0, 0.10)) return 1;
    if (max_drawdown_guard(100.0, 85.0, 0.10)) return 1;
    if (!max_drawdown_guard(0.0, -10.0, 0.05)) return 1;
    return 0;
}

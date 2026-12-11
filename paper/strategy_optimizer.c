#include <stdbool.h>

bool paper_max_drawdown_ok(double equity, double peak, double limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - equity) / peak;
    return dd <= limit;
}

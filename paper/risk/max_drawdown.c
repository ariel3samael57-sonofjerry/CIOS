#include <stdbool.h>

bool paper_max_drawdown(double peak, double current, double limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - current) / peak;
    return dd <= limit;
}

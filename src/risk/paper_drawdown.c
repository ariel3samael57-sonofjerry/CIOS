#include <stdbool.h>

bool paper_max_drawdown_cap(double equity, double peak, double cap) {
    if (peak <= 0.0) return false;
    double dd = (peak - equity) / peak;
    return dd > cap;
}

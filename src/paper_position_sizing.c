#include <stdbool.h>

/* paper-only max drawdown constraint */
bool paper_sizing_ok(double equity, double peak, double max_dd_limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - equity) / peak;
    return dd <= max_dd_limit;
}

double paper_adjust_size(double proposed, double equity, double peak, double max_dd_limit) {
    if (!paper_sizing_ok(equity, peak, max_dd_limit)) return 0.0;
    return proposed;
}

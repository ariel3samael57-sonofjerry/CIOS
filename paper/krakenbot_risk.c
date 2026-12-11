#include <stdbool.h>

/* paper-only max-drawdown guard for walk-forward eval */
bool krakenbot_risk_check(double equity, double peak, double max_dd,
                          bool paper_mode) {
    if (!paper_mode)
        return false;
    double dd = (peak - equity) / peak;
    if (dd > max_dd)
        return false;
    return true;
}

#include <stdbool.h>

bool krakenbot_max_drawdown_guard(double peak, double current, double limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - current) / peak;
    return dd <= limit;
}

#include <stdint.h>

typedef struct {
    int64_t peak;
    int64_t mae;
} mae_tracker;

static void mae_update(mae_tracker *t, int64_t equity) {
    if (equity > t->peak) t->peak = equity;
    int64_t adv = t->peak - equity;
    if (adv > t->mae) t->mae = adv;
}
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

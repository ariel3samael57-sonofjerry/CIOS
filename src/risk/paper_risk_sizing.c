#include <stdint.h>

double paper_risk_sizing(double equity, double peak_equity, double max_dd_limit, double risk_pct) {
    if (max_dd_limit <= 0.0 || risk_pct <= 0.0 || equity <= 0.0) return 0.0;
    double current_dd = (peak_equity - equity) / peak_equity;
    if (current_dd >= max_dd_limit) return 0.0;
    double remaining_dd = max_dd_limit - current_dd;
    return equity * risk_pct * remaining_dd;
}

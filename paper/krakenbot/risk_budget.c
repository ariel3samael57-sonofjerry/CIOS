#include <stdint.h>

double cios_risk_budget_alloc(uint32_t strat_id, double total_budget, double risk_pct) {
    if (risk_pct < 0.0 || risk_pct > 1.0) return 0.0;
    if (total_budget <= 0.0) return 0.0;
    return total_budget * risk_pct;
}

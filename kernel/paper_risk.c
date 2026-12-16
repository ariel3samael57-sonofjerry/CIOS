#include <stdint.h>
static inline double kelly_fraction(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
int paper_risk_check_corr(double pos_corr, double limit) {
    if (pos_corr > limit) return 0;
    return 1;
}
#include "paper_risk.h"

/* paper-only Kelly variant for risk engine */
int32_t paper_kelly_size(uint32_t p_win, uint32_t odds_b, uint32_t bankroll) {
    if (p_win == 0 || odds_b == 0) return 0;
    int64_t f = (int64_t)p_win - ((100 - (int64_t)p_win) * 100) / (int64_t)odds_b;
    if (f < 0) f = 0;
    if (f > 100) f = 100;
    return (int32_t)((f * (int64_t)bankroll) / 10000);
}

int paper_risk_correlation_limit(double corr, double base_limit) {
    if (corr > 0.7) return (int)(base_limit * 0.6);
    if (corr > 0.4) return (int)(base_limit * 0.8);
    return (int)base_limit;
}

double paper_corr_dd_limit(double corr, double base_dd) {
    if (corr < -1.0) corr = -1.0;
    if (corr > 1.0) corr = 1.0;
    return base_dd * (1.0 + corr * 0.5);
}

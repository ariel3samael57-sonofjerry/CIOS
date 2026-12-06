#include "paper_risk.h"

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

#include <stdbool.h>

static double profit_factor(const double* pnls, int n) {
    double g = 0.0, l = 0.0;
    for (int i = 0; i < n; i++) if (pnls[i] > 0) g += pnls[i]; else l -= pnls[i];
    return l > 0.0 ? g / l : 0.0;
}

bool test_profit_factor_stability(void) {
    double f1[] = {1.0, -0.5, 2.0};
    double f2[] = {0.8, -0.4, 1.5};
    double pf1 = profit_factor(f1, 3);
    double pf2 = profit_factor(f2, 3);
    return (pf1 > 1.0 && pf2 > 1.0 && (pf1 - pf2) < 0.5);
}

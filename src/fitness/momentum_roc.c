#include <stdbool.h>

/* paper-only momentum persistence filter using ROC */
double momentum_persistence_filter(const double *prices, int len, bool paper_only) {
    if (!paper_only || len < 2) return 0.0;
    double roc = (prices[len-1] - prices[len-2]) / prices[len-2];
    double persist = roc > 0.0 ? 1.0 : (roc < 0.0 ? -1.0 : 0.0);
    return persist;
}

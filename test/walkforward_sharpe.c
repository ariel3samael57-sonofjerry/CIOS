#include "sharpe.h"

int walkforward_robustness(const double *returns, size_t n, double threshold) {
    if (!returns || n < 2) return 0;
    double s = sharpe_ratio(returns, n);
    return s >= threshold ? 1 : 0;
}

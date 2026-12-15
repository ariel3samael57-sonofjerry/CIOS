#include <stdint.h>

static int32_t sweep_lookback(const double *prices, int32_t n, int32_t min_lb, int32_t max_lb) {
    int32_t best = min_lb;
    double best_sharpe = -1e9;
    for (int32_t lb = min_lb; lb <= max_lb; ++lb) {
        double sum = 0.0, sq = 0.0;
        for (int32_t i = lb; i < n; ++i) {
            double ret = prices[i] - prices[i-lb];
            sum += ret; sq += ret*ret;
        }
        double mean = sum / (n-lb);
        double var = sq / (n-lb) - mean*mean;
        double sharpe = var > 0 ? mean / var : -1e9;
        if (sharpe > best_sharpe) { best_sharpe = sharpe; best = lb; }
    }
    return best;
}

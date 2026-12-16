#include "backtest.h"

double walk_forward_expanding_btc(double *prices, size_t n, size_t min_train) {
    if (n <= min_train) return 0.0;
    double equity = 10000.0;
    for (size_t train_end = min_train; train_end < n; ++train_end) {
        double pred = prices[train_end-1];
        double ret = (prices[train_end] - pred) / pred;
        equity *= (1.0 + ret * 0.1);
    }
    return equity;
}

#include "cios.h"

int paper_backtest_embargo_wf(const double *prices, size_t n,
                              size_t train_len, size_t test_len,
                              size_t embargo, double *out_sharpe) {
    if (!prices || n < train_len + test_len + embargo || !out_sharpe)
        return -1;
    double sum = 0.0;
    size_t windows = 0;
    for (size_t i = 0; i + train_len + embargo + test_len <= n; i += test_len) {
        double ret = (prices[i + train_len + embargo + test_len - 1] -
                      prices[i + train_len + embargo]) / prices[i + train_len + embargo];
        sum += ret;
        windows++;
    }
    *out_sharpe = windows ? sum / windows : 0.0;
    return 0;
}

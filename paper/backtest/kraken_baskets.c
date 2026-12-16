#include <stdint.h>

struct basket { uint64_t assets[4]; double weights[4]; };

double paper_backtest_multi(const struct basket *b, const double *prices, size_t n) {
    double equity = 10000.0;
    for (size_t i = 0; i < n; i++) {
        double ret = 0.0;
        for (int j = 0; j < 4; j++) {
            ret += b->weights[j] * prices[i*4 + j];
        }
        equity *= (1.0 + ret / 100.0);
    }
    return equity;
}

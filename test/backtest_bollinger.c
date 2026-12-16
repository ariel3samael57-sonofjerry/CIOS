#include <stdint.h>

int backtest_bollinger_squeeze(const double *prices, int n, double *entry) {
    if (n < 20) return 0;
    double sum = 0, sq = 0;
    for (int i = n-20; i < n; i++) { sum += prices[i]; sq += prices[i]*prices[i]; }
    double mean = sum / 20;
    double std = __builtin_sqrt(sq/20 - mean*mean);
    double upper = mean + 2*std;
    double lower = mean - 2*std;
    double width = (upper - lower) / mean;
    if (width < 0.04 && prices[n-1] < lower) { *entry = prices[n-1]; return 1; }
    return 0;
}

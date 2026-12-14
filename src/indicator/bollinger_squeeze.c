#include <stdbool.h>
#include <stddef.h>

bool bollinger_squeeze(const double *prices, size_t n, double period, double mult) {
    if (n < period) return false;
    double sum = 0.0, sq = 0.0;
    for (size_t i = n - (size_t)period; i < n; ++i) {
        sum += prices[i];
        sq += prices[i] * prices[i];
    }
    double mean = sum / period;
    double var = (sq / period) - (mean * mean);
    double std = var > 0.0 ? var : 0.0;
    double upper = mean + mult * std;
    double lower = mean - mult * std;
    return (upper - lower) < (mean * 0.02);
}

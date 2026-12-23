#include <math.h>
#include <stdint.h>

typedef struct {
    double upper;
    double middle;
    double lower;
} BollingerBands;

BollingerBands bollinger_bands(const double *prices, int n, int period, double k) {
    BollingerBands bands = {0.0, 0.0, 0.0};
    if (n < period || period < 1) {
        return bands;
    }

    int start = n - period;
    double sum = 0.0;
    for (int i = start; i < n; i++) {
        sum += prices[i];
    }
    double mean = sum / (double)period;

    double sq_sum = 0.0;
    for (int i = start; i < n; i++) {
        double diff = prices[i] - mean;
        sq_sum += diff * diff;
    }
    double variance = sq_sum / (double)period;
    double std_dev = sqrt(variance);

    bands.middle = mean;
    bands.upper = mean + k * std_dev;
    bands.lower = mean - k * std_dev;

    return bands;
}

int bollinger_signal(const double *prices, int n, int period, double k) {
    BollingerBands bands = bollinger_bands(prices, n, period, k);
    if (n < period || period < 1) {
        return 0;
    }
    double last = prices[n - 1];
    if (last < bands.lower) return 1;
    if (last > bands.upper) return -1;
    return 0;
}

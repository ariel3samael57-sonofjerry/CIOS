#include <stdint.h>

static double stoch_osc(double close, double low_n, double high_n) {
    if (high_n == low_n) return 50.0;
    double k = 100.0 * (close - low_n) / (high_n - low_n);
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}

double paper_krakenbot_indicator(double close, double low, double high) {
    return stoch_osc(close, low, high);
}

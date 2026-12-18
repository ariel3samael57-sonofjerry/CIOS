#include "indicators.h"

double aroon_osc(const double *high, const double *low, size_t len, size_t period) {
    if (len < period) return 0.0;
    size_t since_high = 0, since_low = 0;
    double max_h = high[len-1], min_l = low[len-1];
    for (size_t i = 1; i < period && i < len; ++i) {
        if (high[len-1-i] > max_h) { max_h = high[len-1-i]; since_high = i; }
        if (low[len-1-i] < min_l) { min_l = low[len-1-i]; since_low = i; }
    }
    double up = ((period - since_high) * 100.0) / period;
    double dn = ((period - since_low) * 100.0) / period;
    return up - dn;
}
#include <stddef.h>

void aroon_osc(const double *high, const double *low, double *out_up, double *out_down, double *out_osc, size_t len, size_t period) {
    if (!high || !low || !out_up || !out_down || !out_osc || period == 0 || len < period) return;
    for (size_t i = period; i < len; ++i) {
        size_t since_high = 0, since_low = 0;
        double max_h = high[i - period];
        double min_l = low[i - period];
        for (size_t j = 1; j <= period; ++j) {
            size_t idx = i - j;
            if (high[idx] > max_h) { max_h = high[idx]; since_high = j; }
            if (low[idx] < min_l) { min_l = low[idx]; since_low = j; }
        }
        out_up[i] = 100.0 * (period - since_high) / period;
        out_down[i] = 100.0 * (period - since_low) / period;
        out_osc[i] = out_up[i] - out_down[i];
    }
}
#include "aroon.h"

double aroon(double *high, double *low, int len, int period) {
    if (len < period) return 0.0;
    int since_high = 0, since_low = 0;
    double max_h = high[len-1], min_l = low[len-1];
    for (int i = 1; i < period; i++) {
        if (high[len-1-i] > max_h) { max_h = high[len-1-i]; since_high = i; }
        if (low[len-1-i] < min_l) { min_l = low[len-1-i]; since_low = i; }
    }
    double up = ((period - since_high) / (double)period) * 100.0;
    double down = ((period - since_low) / (double)period) * 100.0;
    return up - down;
}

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

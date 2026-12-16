#include <stddef.h>

double macd_signal_slope(const double *signal, size_t len) {
    if (len < 2) return 0.0;
    return (signal[len-1] - signal[len-2]) / 1.0;
}

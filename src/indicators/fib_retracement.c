#include <stdint.h>

void fib_retrace(double high, double low, double *levels, int n) {
    static const double ratios[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    double diff = high - low;
    for (int i = 0; i < n && i < 7; i++) {
        levels[i] = high - diff * ratios[i];
    }
}

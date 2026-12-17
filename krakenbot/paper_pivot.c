#include <stdint.h>

double pivot_breakout(double high, double low, double close, double price) {
    double pivot = (high + low + close) / 3.0;
    if (price > pivot) return 1.0;
    if (price < pivot) return -1.0;
    return 0.0;
}

#include <stdint.h>

int vwap_deviation_filter(double vwap, double price, double threshold) {
    double dev = (price - vwap) / vwap;
    return (dev > -threshold && dev < threshold) ? 1 : 0;
}

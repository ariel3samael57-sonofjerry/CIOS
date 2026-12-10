#include <stdint.h>

double cios_vwap_deviation(double price, double vwap) {
    if (vwap == 0.0) return 0.0;
    return (price - vwap) / vwap;
}

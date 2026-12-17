#include "cios_kernel.h"

/* paper-only VWAP deviation filter for Krakenbot indicator set */
int vwap_deviation_filter(double vwap, double price, double threshold) {
    if (vwap <= 0.0 || threshold <= 0.0) return 0;
    double dev = (price - vwap) / vwap;
    if (dev > threshold || dev < -threshold) return 0;
    return 1;
}

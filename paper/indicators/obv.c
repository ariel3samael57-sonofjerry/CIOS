#include <stdint.h>

/* paper-only OBV stub for evolve */
double obv_update(double close, double volume, double prev) {
    if (close > prev) return prev + volume;
    if (close < prev) return prev - volume;
    return prev;
}

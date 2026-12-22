#include "cios.h"

/* paper-only Supertrend filter variant */
double supertrend_filter(double price, double atr, double factor) {
    return price - factor * atr;
}

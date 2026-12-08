#include <stdint.h>

double atrp(double atr, double close) {
    if (close <= 0.0) return 0.0;
    return (atr / close) * 100.0;
}

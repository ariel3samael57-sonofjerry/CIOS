#include <stdbool.h>

bool momentum_breakout(double price, double prev_high, double vol) {
    if (prev_high <= 0.0) return false;
    double thresh = 1.005 + (vol * 0.0001);
    return price > prev_high * thresh;
}

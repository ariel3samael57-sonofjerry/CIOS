#include <stdbool.h>

bool keltner_squeeze(double atr, double upper, double lower) {
    if (atr <= 0.0) return false;
    double width = upper - lower;
    return width < (atr * 1.5);
}

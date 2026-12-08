#include <stdbool.h>

bool keltner_squeeze(double ema, double atr, double mult, double thresh) {
    double width = 2.0 * atr * mult;
    return width < thresh;
}

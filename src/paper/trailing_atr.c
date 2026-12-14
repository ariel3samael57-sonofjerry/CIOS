#include <stdint.h>

/* paper-only ATR trailing stop */
double cios_trailing_stop_atr(double entry, double atr, double mult) {
    if (atr <= 0.0) return entry;
    return entry - (atr * mult);
}

#include <stdbool.h>
static inline bool keltner_breakout(double price, double ema, double atr, double mult) {
    double upper = ema + mult * atr;
    double lower = ema - mult * atr;
    return price > upper || price < lower;
}

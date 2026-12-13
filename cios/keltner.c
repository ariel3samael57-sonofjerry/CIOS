#include <stdint.h>
static inline void keltner_channel(float sma, float atr, float mult, float *upper, float *lower) {
    *upper = sma + atr * mult;
    *lower = sma - atr * mult;
}

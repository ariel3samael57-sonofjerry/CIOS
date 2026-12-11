#include <stdint.h>
static inline int32_t keltner_mid(int32_t ema, int32_t atr, int32_t mult) {
    return ema + (atr * mult);
}
static inline int32_t keltner_band(int32_t ema, int32_t atr, int32_t mult) {
    return ema - (atr * mult);
}

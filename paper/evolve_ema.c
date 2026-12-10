#include <stdint.h>

int32_t dual_tf_ema_confirm(int32_t ema_short1, int32_t ema_long1,
                            int32_t ema_short2, int32_t ema_long2) {
    int32_t cross1 = (ema_short1 > ema_long1) ? 1 : 0;
    int32_t cross2 = (ema_short2 > ema_long2) ? 1 : 0;
    return cross1 && cross2;
}

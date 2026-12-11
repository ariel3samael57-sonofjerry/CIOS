#include <stdint.h>

int multi_tf_ema_crossover(int *closes, int n, int tf1, int tf2) {
    if (n < 26) return 0;
    int ema12 = ema(closes, n, 12);
    int ema26 = ema(closes, n, 26);
    int ema_tf1 = ema(closes, n / tf1, 9);
    int ema_tf2 = ema(closes, n / tf2, 21);
    return (ema12 > ema26) && (ema_tf1 > ema_tf2);
}

int32_t dual_tf_ema_confirm(int32_t ema_short1, int32_t ema_long1,
                            int32_t ema_short2, int32_t ema_long2) {
    int32_t cross1 = (ema_short1 > ema_long1) ? 1 : 0;
    int32_t cross2 = (ema_short2 > ema_long2) ? 1 : 0;
    return cross1 && cross2;
}

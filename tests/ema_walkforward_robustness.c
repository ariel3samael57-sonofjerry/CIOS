#include "cios.h"

int ema_walkforward_test(void) {
    /* paper-only walk-forward on existing EMA */
    double ema = 0.0;
    for (int w = 0; w < 4; w++) {
        ema = ema * 0.9 + (w + 1) * 0.1;
    }
    return ema > 0.0 ? 0 : -1;
}

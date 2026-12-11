/* paper-only Elder impulse for krakenbot indicator set */
#include "cios_kernel.h"

int elder_impulse_paper(int ema_fast, int ema_slow, int macd_hist) {
    if (ema_fast > ema_slow && macd_hist > 0) return 1;  /* bull */
    if (ema_fast < ema_slow && macd_hist < 0) return -1; /* bear */
    return 0; /* neutral, testnet only */
}

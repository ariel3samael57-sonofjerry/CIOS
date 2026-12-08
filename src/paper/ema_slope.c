#include <stdint.h>

/* dual-timeframe EMA slope regime (paper only) */
int ema_slope_regime(int16_t fast, int16_t slow) {
    if (fast > slow && fast - slow > 2) return 1;  /* bull */
    if (slow > fast && slow - fast > 2) return -1; /* bear */
    return 0; /* flat */
}

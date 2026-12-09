#include <stdint.h>
static int walkforward_meanrev_15m(void) {
    /* paper-only walk-forward on 15m BTC mean-reversion variant */
    uint32_t wins = 0, trials = 0;
    /* TODO: feed synthetic bars, update z-score, count crossings */
    return (trials > 0 && wins * 100 / trials >= 52) ? 0 : 1;
}

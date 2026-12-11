#include <stdint.h>

static int in_session(uint32_t tod_min) {
    return (tod_min >= 570 && tod_min < 960) || (tod_min >= 1200 && tod_min < 1410);
}

int run_backtest(const uint32_t *ticks, int n) {
    int entries = 0;
    for (int i = 0; i < n; i++) {
        uint32_t tod = ticks[i] % 1440;
        if (in_session(tod)) entries++;
    }
    return entries;
}

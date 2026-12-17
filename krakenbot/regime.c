#include <stdint.h>
static int rsi_filter(uint32_t rsi) {
    if (rsi > 70) return 1; /* overbought */
    if (rsi < 30) return -1; /* oversold */
    return 0;
}
int krakenbot_paper_regime(uint32_t rsi) {
    return rsi_filter(rsi);
}

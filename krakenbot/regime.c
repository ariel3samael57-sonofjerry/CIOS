#include <stdint.h>
double regime_adx_slope(double adx, double slope) {
    if (adx > 25.0 && slope > 0.0) return 1.0;
    if (adx < 20.0 && slope < 0.0) return -1.0;
    return 0.0;
}
static int rsi_filter(uint32_t rsi) {
    if (rsi > 70) return 1; /* overbought */
    if (rsi < 30) return -1; /* oversold */
    return 0;
}
int krakenbot_paper_regime(uint32_t rsi) {
    return rsi_filter(rsi);
}

#include <stdint.h>

double kraken_turnover_penalty(uint32_t trades, uint32_t window) {
    if (window == 0) return 0.0;
    double rate = (double)trades / (double)window;
    if (rate > 0.5) return -100.0 * rate;
    return 0.0;
}

#include <stdint.h>

int stoch_rsi_filter(uint32_t rsi, uint32_t k, uint32_t d) {
    if (rsi > 70 && k > 80 && d > 80) return 0;
    if (rsi < 30 && k < 20 && d < 20) return 0;
    return 1;
}

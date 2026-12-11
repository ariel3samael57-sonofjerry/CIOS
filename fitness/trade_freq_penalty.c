#include <stdint.h>

double trade_freq_penalty(uint32_t trades, uint32_t limit) {
    if (trades <= limit) return 0.0;
    return (double)(trades - limit) * 0.05;
}

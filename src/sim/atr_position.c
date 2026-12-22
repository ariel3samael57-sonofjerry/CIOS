#include <stdint.h>

uint64_t atr_position_size(uint64_t equity, uint64_t atr, uint8_t mult) {
    if (!atr) return 0;
    return (equity / atr) * mult;
}

#include <stdint.h>

int rsi_confluence(uint8_t r1, uint8_t r2, uint8_t r3) {
    if (r1 > 50 && r2 > 50 && r3 > 50) return 1;
    if (r1 < 50 && r2 < 50 && r3 < 50) return 1;
    return 0;
}

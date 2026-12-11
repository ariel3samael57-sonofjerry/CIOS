#include <stdint.h>
static inline int adx_gate(uint32_t plus_di, uint32_t minus_di, uint32_t adx) {
    if (adx < 25) return 0;
    if (plus_di <= minus_di) return 0;
    return 1;
}

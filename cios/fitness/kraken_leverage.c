#include <stdint.h>
uint32_t dynamic_leverage_cap(uint32_t fitness) {
    if (fitness > 100) return 5;
    if (fitness > 50) return 10;
    return 20;
}

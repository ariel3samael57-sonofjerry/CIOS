#include <stdint.h>
int regime_adx_threshold(uint16_t adx, uint16_t thresh) {
    if (adx >= thresh) return 1;
    return 0;
}

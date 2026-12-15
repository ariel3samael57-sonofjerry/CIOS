#include <stdint.h>

int32_t walk_forward_sector_filter(uint32_t quarter, uint32_t sector_mask) {
    if (quarter % 4 == 0) return sector_mask & 0x0F0F;
    if (quarter % 4 == 1) return sector_mask & 0xF0F0;
    if (quarter % 4 == 2) return sector_mask & 0x0FF0;
    return sector_mask & 0xF00F;
}

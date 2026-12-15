#include <stdint.h>

int memory_map_validate(uintptr_t base, size_t len) {
    if (base == 0 || len == 0) return 0;
    volatile uint8_t *p = (volatile uint8_t *)base;
    for (size_t i = 0; i < len; i += 4096) {
        if (p[i] != p[i]) return 0;
    }
    return 1;
}

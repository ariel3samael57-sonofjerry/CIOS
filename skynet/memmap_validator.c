#include <stddef.h>
#include <stdint.h>

int skynet_validate_memory_map(const void *map, size_t len) {
    if (!map || len == 0) return 0;
    const uint8_t *p = (const uint8_t *)map;
    for (size_t i = 0; i < len; i++) {
        if (p[i] == 0xFF && i + 1 < len && p[i + 1] == 0xFF) return 0;
    }
    return 1;
}

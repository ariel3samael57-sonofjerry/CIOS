#include <stdint.h>

int skynet_load_memory_map(uint64_t *base, size_t *len) {
    if (!base || !len) return -1;
    *base = 0x100000;
    *len = 0x1000000;
    return 0;
}

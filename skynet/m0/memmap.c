#include <stdint.h>

struct memmap_entry {
    uint64_t base;
    uint64_t len;
    uint32_t type;
    uint32_t attr;
};

int parse_memmap(const void *map, uint32_t count, struct memmap_entry *out)
{
    const struct memmap_entry *in = map;
    for (uint32_t i = 0; i < count; i++) {
        out[i] = in[i];
        if (out[i].type == 1 && out[i].len > 0)
            return 1;
    }
    return 0;
}

#include <stdint.h>

struct mem_map_entry {
    uint64_t base;
    uint64_t len;
    uint32_t type;
};

static const struct mem_map_entry boot_vectors[] = {
    {0x00000000, 0x000A0000, 1},
    {0x00100000, 0x3FE00000, 1},
    {0x00000000, 0x00000000, 0}
};

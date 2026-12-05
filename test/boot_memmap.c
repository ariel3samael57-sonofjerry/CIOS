#include <stdint.h>

struct mem_region {
    uint64_t base;
    uint64_t len;
    uint32_t type;
};

int boot_memmap_parse(const void *desc, struct mem_region *out, int max);

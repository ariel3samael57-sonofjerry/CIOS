#include <stdint.h>

struct memmap_entry {
    uint64_t base;
    uint64_t len;
    uint32_t type;
};

int parse_boot_memmap(const void *buf, size_t len, struct memmap_entry *out, size_t max);

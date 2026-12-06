#include <stdint.h>

struct memmap {
    uint64_t base;
    uint64_t size;
};

int memmap_validate(const struct memmap *m) {
    return m && m->size > 0;
}

#include <stdint.h>

static inline uint64_t regmap_read(uintptr_t base, size_t off) {
    volatile uint64_t *p = (volatile uint64_t *)(base + off);
    return *p;
}

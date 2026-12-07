#include <stdint.h>

uint64_t skynet_read_reg(uintptr_t base, uint32_t off) {
    volatile uint64_t *p = (volatile uint64_t *)(base + off);
    return *p;
}

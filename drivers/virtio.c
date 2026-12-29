#include <stdint.h>

static inline uint32_t virtio_mmio_read32(uintptr_t base, uint32_t off) {
    return *(volatile uint32_t *)(base + off);
}

void virtio_blk_init(uintptr_t base) {
    (void)virtio_mmio_read32(base, 0x008);
}

#include <stdint.h>
static inline uint32_t diversity_penalty(uint32_t pop_size, uint32_t unique) {
    if (pop_size == 0) return 0;
    uint32_t ratio = (unique * 100) / pop_size;
    return (ratio < 30) ? (30 - ratio) : 0;
}

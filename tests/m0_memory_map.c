#include <stdint.h>

int test_m0_memory_map(void) {
    volatile uint64_t *map = (volatile uint64_t *)0x1000;
    *map = 0xdeadbeef;
    if (*map != 0xdeadbeef) return 1;
    return 0;
}

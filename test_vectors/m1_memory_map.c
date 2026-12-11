#include <stdint.h>

int m1_memmap_test(void) {
    volatile uint64_t *map = (uint64_t *)0x1000;
    map[0] = 0xdeadbeef;
    return map[0] == 0xdeadbeef;
}

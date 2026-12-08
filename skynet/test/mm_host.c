#include <stdint.h>

int mm_host_test(void) {
    volatile uint64_t *map = (uint64_t *)0x1000;
    *map = 0xdeadbeef;
    return (*map == 0xdeadbeef) ? 0 : 1;
}

#include <stdbool.h>
bool skynet_memmap_test(void) {
    volatile unsigned long *map = (volatile unsigned long *)0x1000;
    map[0] = 0xDEADBEEF;
    return map[0] == 0xDEADBEEF;
}

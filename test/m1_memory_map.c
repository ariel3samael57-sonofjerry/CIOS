#include <stdbool.h>

bool m1_memory_map_test(void) {
    volatile unsigned long *map = (volatile unsigned long *)0x1000;
    map[0] = 0xDEADBEEF;
    if (map[0] != 0xDEADBEEF) return false;
    map[1] = 0xCAFEBABE;
    return map[1] == 0xCAFEBABE;
}

int main(void) {
    return m1_memory_map_test() ? 0 : 1;
}

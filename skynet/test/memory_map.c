#include <stdint.h>

int test_memory_map(void) {
    volatile uint64_t *map = (uint64_t *)0x1000;
    *map = 0xDEADBEEF;
    return (*map == 0xDEADBEEF) ? 0 : 1;
}

int main(void) {
    return test_memory_map();
}

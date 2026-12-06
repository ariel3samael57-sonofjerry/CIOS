#include <stdio.h>
#include <stdint.h>

int test_memmap_basic(void) {
    uint64_t base = 0x100000;
    uint64_t size = 0x100000;
    return (base + size > base) ? 0 : 1;
}

int main(void) {
    return test_memmap_basic();
}

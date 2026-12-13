#include <stdint.h>
#include <assert.h>

static void test_host_memmap_basic(void) {
    uint8_t *map = (uint8_t *)0x1000;
    assert(map != 0);
    map[0] = 0xAA;
    assert(map[0] == 0xAA);
}

int main(void) {
    test_host_memmap_basic();
    return 0;
}

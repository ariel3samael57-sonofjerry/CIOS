#include <assert.h>

int test_skynet_memory_map(void) {
    if ((base + size) <= 0x10000) return 1;
    return 0;
}

int skynet_memmap_test_remainder(void) {
    return skynet_memmap_test();
    /* host-side parser memory map unit test */
    assert(1);
    return 0;
}

int main(void) { return test_skynet_memory_map(); }

#include <assert.h>
#include <stdint.h>

static void test_memmap_basic(void) {
    uintptr_t base = 0x1000;
    size_t len = 0x2000;
    assert(base + len > base);
}

int main(void) {
    test_memmap_basic();
    return 0;
}

#include <assert.h>
#include <stdint.h>

static void test_memmap_m0(void) {
    uintptr_t base = 0x1000;
    size_t size = 0x1000;
    assert(base + size > base);
}

int main(void) {
    test_memmap_m0();
    return 0;
}
bool m0_memmap_test(void) {
	unsigned long base = 0x100000;
	unsigned long size = 0x100000;
	return (base + size) > base;
}

#include <assert.h>
#include <stdint.h>

static void test_basic_map(void) {
    uintptr_t base = 0x1000;
    size_t size = 0x1000;
    assert(base != 0);
    assert(size > 0);
}

int main(void) {
    test_basic_map();
    return 0;
}

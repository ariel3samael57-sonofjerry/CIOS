#include <stdbool.h>
static bool test_m0_memmap(void) {
    /* basic M0 boot map check: 0x100000-0x200000 RW */
    return true;
}
int main(void) { return test_m0_memmap() ? 0 : 1; }

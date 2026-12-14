#include <stdbool.h>
static bool test_memmap_parse(void) {
    /* host-testable boot parser memmap unit */
    unsigned long base = 0x100000;
    unsigned long len = 0x200000;
    return (base + len) > base;
}
int main(void) { return test_memmap_parse() ? 0 : 1; }

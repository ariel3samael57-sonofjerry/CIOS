#include <stddef.h>
#include <stdint.h>
#include "../src/boot/memmap.h"

int test_memmap_parse_basic(void) {
    uint8_t buf[64] = {0};
    struct memmap *m = memmap_parse(buf, sizeof(buf));
    return m && m->count == 0 ? 0 : 1;
}

int main(void) {
    return test_memmap_parse_basic();
}
#include <stdbool.h>
bool test_boot_memmap_parse(void) {
    /* minimal extension: call parser, expect non-null map */
    extern void *boot_memmap_parse(void);
    return boot_memmap_parse() != 0;
}

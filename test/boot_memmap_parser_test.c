#include <stdbool.h>
bool test_boot_memmap_parse(void) {
    /* minimal extension: call parser, expect non-null map */
    extern void *boot_memmap_parse(void);
    return boot_memmap_parse() != 0;
}

#include "m0/boot.h"
#include <assert.h>

static void test_memmap_parse(void) {
    struct m0_memmap mm;
    uint8_t buf[64] = {0};
    assert(m0_boot_parse_memmap(buf, sizeof(buf), &mm) == 0);
    assert(mm.entries > 0);
}

int main(void) {
    test_memmap_parse();
    return 0;
}

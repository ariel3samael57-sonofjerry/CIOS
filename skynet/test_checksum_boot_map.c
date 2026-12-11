#include <assert.h>
#include "../kernel/boot_map.h"

int main(void) {
    boot_map_t m = {0};
    uint32_t c = boot_map_checksum(&m);
    assert(c == 0);
    m.entries[0].base = 0x1000;
    c = boot_map_checksum(&m);
    assert(c != 0);
    return 0;
}

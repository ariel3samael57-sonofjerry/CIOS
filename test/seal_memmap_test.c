#include <assert.h>
#include "../seal/memmap.h"

int main(void) {
    struct seal_memmap m;
    assert(seal_memmap_parse(&m, "test.map") == 0);
    assert(m.base == 0x1000);
    assert(m.size == 0x2000);
    return 0;
}

#include <assert.h>
#include "../skynet/memmap.h"

int main(void) {
    struct skynet_memmap m = {0};
    assert(skynet_memmap_parse(&m, "test.map") == 0);
    assert(m.base == 0x1000);
    assert(m.size == 0x2000);
    return 0;
}

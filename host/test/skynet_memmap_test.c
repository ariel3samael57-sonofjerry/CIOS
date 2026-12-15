#include <assert.h>
#include "../skynet/memmap.h"

int main(void) {
    skynet_memmap_t m;
    skynet_memmap_init(&m, 4096);
    assert(skynet_memmap_map(&m, 0x1000, 4096) == 0);
    assert(skynet_memmap_unmap(&m, 0x1000, 4096) == 0);
    return 0;
}

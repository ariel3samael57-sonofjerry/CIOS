#include <assert.h>
#include "../kernel/mmap.h"

int main(void) {
    mem_map_t m0;
    mmap_init(&m0, 0);
    assert(mmap_size(&m0) == 0);
    mmap_add(&m0, 0x1000, 0x1000);
    assert(mmap_size(&m0) == 0x1000);
    return 0;
}

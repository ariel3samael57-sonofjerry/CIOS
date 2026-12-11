#include <assert.h>
#include "mmap_parser.h"

int main(void) {
    struct mem_map m;
    assert(parse_mem_map("0x1000-0x2000", &m) == 0);
    assert(m.base == 0x1000);
    assert(m.size == 0x1000);
    return 0;
}

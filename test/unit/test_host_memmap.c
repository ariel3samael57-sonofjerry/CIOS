#include <assert.h>
#include "../include/cios/memmap.h"

int main(void) {
    struct cios_memmap_entry e[4];
    size_t n = cios_parse_host_memmap(e, 4);
    assert(n > 0 && n <= 4);
    assert(e[0].base == 0 && e[0].len > 0);
    return 0;
}

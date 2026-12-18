#include <assert.h>
#include <stdint.h>

struct memmap_entry {
    uint64_t base;
    uint64_t len;
    uint32_t type;
};

int skynet_parse_memmap(const void *buf, size_t len, struct memmap_entry *out, size_t max);

int main(void) {
    uint8_t buf[16] = {0};
    struct memmap_entry e[2];
    int n = skynet_parse_memmap(buf, sizeof(buf), e, 2);
    assert(n >= 0 && n <= 2);
    return 0;
}
#include <assert.h>
#include "../skynet/memmap.h"

int main(void) {
    struct skynet_memmap m = {0};
    assert(skynet_memmap_parse(&m, "test.map") == 0);
    assert(m.base == 0x1000);
    assert(m.size == 0x2000);
    return 0;
}

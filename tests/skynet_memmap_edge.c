#include <assert.h>
#include <stddef.h>

extern int skynet_memmap_parse(const char *buf, size_t len);

int main(void) {
    assert(skynet_memmap_parse("", 0) == 0);
    assert(skynet_memmap_parse(NULL, 0) == -1);
    assert(skynet_memmap_parse("\0", 1) == -1);
    assert(skynet_memmap_parse("x", 1) == -1);
    assert(skynet_memmap_parse("map:0", 5) == 0);
    return 0;
}

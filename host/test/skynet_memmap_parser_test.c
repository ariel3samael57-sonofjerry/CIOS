#include <stdio.h>
#include <assert.h>

int skynet_memmap_parse(const char *s, size_t *out);

int main(void) {
    size_t v;
    assert(skynet_memmap_parse("0x1000:4K", &v) == 0);
    assert(v == 4096);
    assert(skynet_memmap_parse("bad", &v) == -1);
    puts("PASS");
    return 0;
}

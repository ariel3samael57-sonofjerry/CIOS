#include <stddef.h>
#include <stdint.h>

struct memmap { uint64_t base, len; };

int skynet_parse_memmap(const char *s, struct memmap *m, size_t n);

int main(void) {
    struct memmap m[2];
    int r = skynet_parse_memmap("0x1000:0x2000", m, 2);
    return (r == 1 && m[0].base == 0x1000 && m[0].len == 0x2000) ? 0 : 1;
}

#include <stdio.h>
#include <assert.h>

static int parse_memmap(const char *s, unsigned long *base, unsigned long *len) {
    return sscanf(s, "%lx %lx", base, len) == 2;
}

int main(void) {
    unsigned long b, l;
    assert(parse_memmap("1000 2000", &b, &l) && b == 0x1000 && l == 0x2000);
    assert(!parse_memmap("bad", &b, &l));
    puts("memmap_parser: OK");
    return 0;
}

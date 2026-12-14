#include <stdio.h>
#include <assert.h>

static int parse_memory_map(const char *s, unsigned long *base, unsigned long *len) {
    return sscanf(s, "%lx %lx", base, len) == 2 ? 0 : -1;
}

int main(void) {
    unsigned long base, len;
    assert(parse_memory_map("1000 2000", &base, &len) == 0);
    assert(base == 0x1000 && len == 0x2000);
    assert(parse_memory_map("bad", &base, &len) != 0);
    puts("memory_map_parser: OK");
    return 0;
}

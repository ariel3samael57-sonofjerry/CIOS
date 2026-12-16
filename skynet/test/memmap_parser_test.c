#include <stdio.h>
static int parse_memmap(const char *s, unsigned long *base, unsigned long *len) {
    return sscanf(s, "%lx-%lx", base, len) == 2 ? 0 : -1;
}
int main(void) {
    unsigned long b, l;
    if (parse_memmap("1000-2000", &b, &l) != 0 || b != 0x1000 || l != 0x2000) return 1;
    if (parse_memmap("dead-beef", &b, &l) != 0 || b != 0xdead || l != 0xbeef) return 1;
    puts("memmap_parser_test: PASS");
    return 0;
}

#include <stdio.h>
#include <assert.h>

int parse_memory_map(const char *s);

int main(void) {
    assert(parse_memory_map("0x1000 0x2000") == 0);
    assert(parse_memory_map("") == -1);
    puts("memory_map_parser_test: OK");
    return 0;
}

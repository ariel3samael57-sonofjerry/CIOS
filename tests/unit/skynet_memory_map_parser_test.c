#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "skynet_memory_map_parser.h"

void test_parse_memory_map() {
    const char *memory_map = "0x1000-0x2000 RO\n0x2000-0x3000 RW";
    struct MemoryMapEntry entries[2];
    int count = parse_memory_map(memory_map, entries);

    if (count != 2) {
        fprintf(stderr, "Test failed: Expected 2 entries, got %d\n", count);
        exit(EXIT_FAILURE);
    }

    if (entries[0].start != 0x1000 || entries[0].end != 0x2000 || strcmp(entries[0].type, "RO") != 0) {
        fprintf(stderr, "Test failed: Entry 0 mismatch\n");
        exit(EXIT_FAILURE);
    }

    if (entries[1].start != 0x2000 || entries[1].end != 0x3000 || strcmp(entries[1].type, "RW") != 0) {
        fprintf(stderr, "Test failed: Entry 1 mismatch\n");
        exit(EXIT_FAILURE);
    }

    printf("All tests passed!\n");
}

int main() {
    test_parse_memory_map();
    return 0;
}

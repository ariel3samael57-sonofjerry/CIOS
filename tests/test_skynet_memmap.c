#include <stdio.h>
#include <string.h>
#include "skynet_memmap.h"

static int test_parse_valid(void) {
    const char *input = "0x0000-0x1000:rw";
    skynet_memmap_t map;
    if (skynet_memmap_parse(input, &map) != 0) return 1;
    if (map.start != 0x0000) return 1;
    if (map.end != 0x1000) return 1;
    if (map.flags != SKYNET_MEMMAP_RW) return 1;
    return 0;
}

static int test_parse_invalid(void) {
    const char *input = "invalid";
    skynet_memmap_t map;
    if (skynet_memmap_parse(input, &map) == 0) return 1;
    return 0;
}

static int test_parse_null(void) {
    skynet_memmap_t map;
    if (skynet_memmap_parse(NULL, &map) != -1) return 1;
    return 0;
}

int main(void) {
    int failures = 0;
    if (test_parse_valid()) { printf("FAIL: test_parse_valid\n"); failures++; }
    if (test_parse_invalid()) { printf("FAIL: test_parse_invalid\n"); failures++; }
    if (test_parse_null()) { printf("FAIL: test_parse_null\n"); failures++; }
    if (failures == 0) {
        printf("PASS: all skynet memmap tests\n");
        return 0;
    }
    return 1;
}

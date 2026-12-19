#include <stdio.h>
#include <string.h>
#include "skynet/memmap.h"

static int failures = 0;

static void assert_eq(const char *msg, int expected, int actual) {
    if (expected != actual) {
        printf("FAIL: %s (expected %d, got %d)\n", msg, expected, actual);
        failures++;
    }
}

int main(void) {
    const char *input = "0x1000-0x2000 r--p 00000000 00:00 0 /dev/null";
    skynet_memmap_entry_t entry;

    int ret = skynet_parse_memmap_line(input, &entry);
    assert_eq("parse return", 0, ret);
    assert_eq("start addr", 0x1000, (int)entry.start);
    assert_eq("end addr", 0x2000, (int)entry.end);
    assert_eq("perms len", 4, (int)strlen(entry.perms));
    assert_eq("perms val", 0, strcmp(entry.perms, "r--p"));

    const char *bad_input = "invalid line";
    ret = skynet_parse_memmap_line(bad_input, &entry);
    assert_eq("bad parse return", -1, ret);

    if (failures == 0) {
        printf("PASS: all memmap tests passed\n");
        return 0;
    }
    return 1;
}

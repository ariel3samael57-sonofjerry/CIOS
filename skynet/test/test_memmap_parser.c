#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <assert.h>

typedef struct {
    uint64_t start;
    uint64_t end;
    char perms[5];
} memmap_entry_t;

static int parse_memmap_line(const char *line, memmap_entry_t *entry) {
    if (!line || !entry) return -1;
    
    uint64_t start, end;
    char perms[5] = {0};
    
    if (sscanf(line, "%lx-%lx %4s", &start, &end, perms) != 3) {
        return -1;
    }
    
    entry->start = start;
    entry->end = end;
    strncpy(entry->perms, perms, 4);
    entry->perms[4] = '\0';
    
    return 0;
}

int main(void) {
    memmap_entry_t entry;
    
    // Test valid line
    const char *valid_line = "00400000-00401000 r--p 00000000 08:01 1234";
    assert(parse_memmap_line(valid_line, &entry) == 0);
    assert(entry.start == 0x00400000);
    assert(entry.end == 0x00401000);
    assert(strcmp(entry.perms, "r--p") == 0);
    
    // Test invalid line (missing fields)
    const char *invalid_line = "00400000 r--p";
    assert(parse_memmap_line(invalid_line, &entry) == -1);
    
    // Test NULL input
    assert(parse_memmap_line(NULL, &entry) == -1);
    
    // Test NULL output
    assert(parse_memmap_line(valid_line, NULL) == -1);
    
    // Test empty string
    assert(parse_memmap_line("", &entry) == -1);
    
    // Test malformed address
    const char *malformed = "abc-def r--p 00000000 08:01 1234";
    assert(parse_memmap_line(malformed, &entry) == -1);
    
    // Test valid line with different permissions
    const char *valid_line2 = "7f1234567000-7f1234568000 rw-p 00000000 00:00 0";
    assert(parse_memmap_line(valid_line2, &entry) == 0);
    assert(entry.start == 0x7f1234567000ULL);
    assert(entry.end == 0x7f1234568000ULL);
    assert(strcmp(entry.perms, "rw-p") == 0);
    
    printf("All memmap parser tests passed\n");
    return 0;
}

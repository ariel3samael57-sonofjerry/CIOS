#include <stdio.h>
#include <stdint.h>
#include <string.h>

/* Proposed memory map extensions for M1 prep */

#define MM_BASE 0x10000000UL
#define MM_SIZE 0x00100000UL

typedef struct {
    uint32_t magic;
    uint32_t version;
    uint64_t base;
    uint64_t size;
} mm_header_t;

static int test_header_layout(void) {
    mm_header_t h;
    memset(&h, 0, sizeof(h));
    h.magic = 0x43494F53; /* CIOS */
    h.version = 1;
    h.base = MM_BASE;
    h.size = MM_SIZE;

    if (h.magic != 0x43494F53) return 1;
    if (h.version != 1) return 1;
    if (h.base != MM_BASE) return 1;
    if (h.size != MM_SIZE) return 1;
    if (sizeof(h) != 24) return 1; /* 4+4+8+8 = 24 bytes */
    return 0;
}

static int test_alignment(void) {
    if ((MM_BASE % 4096) != 0) return 1;
    if ((MM_SIZE % 4096) != 0) return 1;
    return 0;
}

int main(void) {
    int rc = 0;
    rc |= test_header_layout();
    rc |= test_alignment();
    if (rc == 0) {
        printf("PASS\n");
        return 0;
    }
    printf("FAIL\n");
    return 1;
}

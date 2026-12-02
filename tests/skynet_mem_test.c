#include <stdio.h>
#include <string.h>
#include "skynet_mem.h"

static int tests_run = 0;
static int tests_failed = 0;

#define ASSERT(cond, msg) do { \
    tests_run++; \
    if (!(cond)) { \
        tests_failed++; \
        printf("FAIL: %s\n", msg); \
    } \
} while(0)

void test_malloc_free(void) {
    void *ptr = skynet_malloc(64);
    ASSERT(ptr != NULL, "malloc returned NULL");
    if (ptr) {
        memset(ptr, 0xAA, 64);
        skynet_free(ptr);
    }
}

void test_malloc_zero(void) {
    void *ptr = skynet_malloc(0);
    ASSERT(ptr != NULL, "malloc(0) returned NULL");
    if (ptr) {
        skynet_free(ptr);
    }
}

int main(void) {
    test_malloc_free();
    test_malloc_zero();
    
    if (tests_failed > 0) {
        printf("%d/%d tests failed\n", tests_failed, tests_run);
        return 1;
    }
    
    printf("All %d tests passed\n", tests_run);
    return 0;
}

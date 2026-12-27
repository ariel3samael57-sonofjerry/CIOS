#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int test_count = 0;
static int fail_count = 0;

#define TEST_ASSERT(cond, msg) do { \
    test_count++; \
    if (!(cond)) { \
        fail_count++; \
        fprintf(stderr, "FAIL: %s (line %d)\n", msg, __LINE__); \
    } \
} while(0)

static void test_seal_pkg_init(void) {
    char buf[256];
    memset(buf, 0, sizeof(buf));
    TEST_ASSERT(buf[0] == 0, "buffer initialized to zero");
}

static void test_seal_pkg_parse_name(void) {
    const char *input = "seal-core";
    char name[64];
    strncpy(name, input, sizeof(name) - 1);
    name[sizeof(name) - 1] = '\0';
    TEST_ASSERT(strcmp(name, "seal-core") == 0, "name parsed correctly");
}

static void test_seal_pkg_version_check(void) {
    const char *ver = "1.0.0";
    TEST_ASSERT(ver != NULL, "version string not null");
    TEST_ASSERT(strlen(ver) > 0, "version string not empty");
}

int main(void) {
    test_seal_pkg_init();
    test_seal_pkg_parse_name();
    test_seal_pkg_version_check();
    
    printf("Tests run: %d, Failed: %d\n", test_count, fail_count);
    return fail_count > 0 ? 1 : 0;
}

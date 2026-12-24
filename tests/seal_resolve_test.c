#include <stdio.h>
#include <string.h>
#include "seal_resolve.h"

static int tests_passed = 0;
static int tests_failed = 0;

#define ASSERT_EQ_INT(a, b) do { \
    if ((a) != (b)) { \
        printf("FAIL: %s:%d: %d != %d\n", __FILE__, __LINE__, (a), (b)); \
        tests_failed++; \
        return; \
    } \
} while(0)

void test_resolve_simple(void) {
    seal_pkg_t pkg = { .name = "foo", .version = "1.0.0" };
    seal_resolver_t res;
    if (seal_resolver_init(&res) != 0) {
        printf("FAIL: init\n");
        tests_failed++;
        return;
    }
    if (seal_resolver_add(&res, &pkg) != 0) {
        printf("FAIL: add\n");
        tests_failed++;
        return;
    }
    seal_pkg_t out;
    if (seal_resolver_resolve(&res, "foo", &out) != 0) {
        printf("FAIL: resolve\n");
        tests_failed++;
        return;
    }
    ASSERT_EQ_INT(strcmp(out.name, "foo"), 0);
    ASSERT_EQ_INT(strcmp(out.version, "1.0.0"), 0);
    seal_resolver_free(&res);
    tests_passed++;
}

int main(void) {
    test_resolve_simple();
    printf("Passed: %d, Failed: %d\n", tests_passed, tests_failed);
    return tests_failed > 0 ? 1 : 0;
}

#include <stdio.h>
#include <string.h>
#include <stdlib.h>

/* Mock SEAL loader interface */
typedef struct {
    const char *name;
    int loaded;
} seal_pkg_t;

int seal_load(const char *path, seal_pkg_t *pkg) {
    if (!path || !pkg) return -1;
    if (path[0] != '/') return -1;
    pkg->name = path;
    pkg->loaded = 1;
    return 0;
}

static int tests_run = 0;
static int tests_failed = 0;

#define ASSERT(cond) do { \
    tests_run++; \
    if (!(cond)) { \
        tests_failed++; \
        fprintf(stderr, "FAIL: %s:%d: %s\n", __FILE__, __LINE__, #cond); \
    } \
} while(0)

void test_seal_loader(void) {
    seal_pkg_t pkg;
    memset(&pkg, 0, sizeof(pkg));

    /* Valid path */
    int rc = seal_load("/seal/test.pkg", &pkg);
    ASSERT(rc == 0);
    ASSERT(pkg.loaded == 1);
    ASSERT(strcmp(pkg.name, "/seal/test.pkg") == 0);

    /* Invalid path (not absolute) */
    rc = seal_load("relative.pkg", &pkg);
    ASSERT(rc == -1);

    /* Null args */
    rc = seal_load(NULL, &pkg);
    ASSERT(rc == -1);
    rc = seal_load("/valid.pkg", NULL);
    ASSERT(rc == -1);
}

int main(void) {
    test_seal_loader();
    if (tests_failed > 0) {
        fprintf(stderr, "%d/%d tests failed\n", tests_failed, tests_run);
        return 1;
    }
    printf("All %d tests passed\n", tests_run);
    return 0;
}

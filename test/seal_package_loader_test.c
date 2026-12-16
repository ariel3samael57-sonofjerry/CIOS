#include <assert.h>

int seal_pkg_load(const char *path);

static void test_load(void) {
    assert(seal_pkg_load("pkg.seal") == 0);
}

int main(void) {
    test_load();
    return 0;
}

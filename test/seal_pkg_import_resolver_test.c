#include <assert.h>
#include "../seal/pkg_import_resolver.h"

static void test_resolve_basic(void) {
    const char *res = seal_resolve_pkg("core");
    assert(res != NULL);
    assert(res[0] != '\0');
}

int main(void) {
    test_resolve_basic();
    return 0;
}

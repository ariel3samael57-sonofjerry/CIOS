#include <assert.h>
#include "../seal/import.h"

int main(void) {
    const char *spec = "pkg:foo@1.0";
    char resolved[64];
    int n = seal_resolve_import(spec, resolved, sizeof resolved);
    assert(n > 0);
    assert(resolved[0] == '/');
    return 0;
}

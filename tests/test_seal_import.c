#include <assert.h>
#include "seal.h"

int main(void) {
    /* Verify that the SEAL import resolver can locate a known module.
       The function seal_resolve_import should return 0 on success. */
    int result = seal_resolve_import("core");
    assert(result == 0);
    return 0;
}


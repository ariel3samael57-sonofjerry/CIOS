#include <stdio.h>
#include <string.h>
#include "seal.h"

static int test_resolve_basic(void) {
    seal_pkg_t pkg;
    memset(&pkg, 0, sizeof(pkg));
    pkg.name = "core";
    pkg.version = "1.0.0";
    
    seal_resolver_t res;
    if (seal_resolver_init(&res) != 0) return 1;
    
    if (seal_resolver_add(&res, &pkg) != 0) return 1;
    
    const seal_pkg_t *found = seal_resolver_find(&res, "core", "1.0.0");
    if (!found || strcmp(found->name, "core") != 0) return 1;
    
    seal_resolver_free(&res);
    return 0;
}

static int test_resolve_missing(void) {
    seal_resolver_t res;
    if (seal_resolver_init(&res) != 0) return 1;
    
    const seal_pkg_t *found = seal_resolver_find(&res, "nonexistent", "0.0.1");
    if (found != NULL) return 1;
    
    seal_resolver_free(&res);
    return 0;
}

int main(void) {
    int failures = 0;
    
    if (test_resolve_basic() != 0) {
        printf("FAIL: test_resolve_basic\n");
        failures++;
    }
    if (test_resolve_missing() != 0) {
        printf("FAIL: test_resolve_missing\n");
        failures++;
    }
    
    return failures;
}

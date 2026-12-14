#include "type_checker.h"
#include <assert.h>

int main(void) {
    Type t = check_contract_literal("contract { }");
    assert(t.kind == TYPE_CONTRACT);
    assert(check_contract_literal("bad") == TYPE_ERROR);
    return 0;
}

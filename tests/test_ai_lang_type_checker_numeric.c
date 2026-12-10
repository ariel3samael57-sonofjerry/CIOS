#include "ai_lang_type_checker.h"
#include <assert.h>

int main(void) {
    assert(type_check_numeric_literal("42") == TYPE_INT);
    assert(type_check_numeric_literal("3.14") == TYPE_FLOAT);
    assert(type_check_numeric_literal("-0") == TYPE_INT);
    return 0;
}

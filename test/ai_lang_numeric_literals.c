#include "ai_lang.h"
#include <assert.h>

int main(void) {
    assert(ai_lang_infer_type("42") == AI_TYPE_I64);
    assert(ai_lang_infer_type("3.14") == AI_TYPE_F64);
    assert(ai_lang_infer_type("0xFF") == AI_TYPE_U64);
    assert(ai_lang_infer_type("-1") == AI_TYPE_I64);
    return 0;
}

#include "ai_lang_type.h"
#include <assert.h>

static void test_dim_annot_parse(void) {
    Type t;
    assert(ai_lang_parse_dim_annot("[N, M]", &t) == 0);
    assert(t.rank == 2);
}

static void test_dim_annot_mismatch(void) {
    Type t1, t2;
    ai_lang_parse_dim_annot("[N]", &t1);
    ai_lang_parse_dim_annot("[M]", &t2);
    assert(ai_lang_dim_compatible(&t1, &t2) == 0);
}

int main(void) {
    test_dim_annot_parse();
    test_dim_annot_mismatch();
    return 0;
}

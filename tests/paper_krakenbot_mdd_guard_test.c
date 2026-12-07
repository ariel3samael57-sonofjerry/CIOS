#include <assert.h>
#include "../src/risk/mdd_guard.h"

static void test_mdd_guard_paper(void) {
    mdd_state s = {0};
    assert(mdd_update(&s, 100.0, 1) == 0);
    assert(mdd_update(&s, 95.0, 1) == 0);
    assert(mdd_update(&s, 80.0, 1) == 1); /* breach */
}

int main(void) {
    test_mdd_guard_paper();
    return 0;
}

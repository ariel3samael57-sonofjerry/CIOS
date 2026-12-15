#include <assert.h>
#include "risk.h"

static void test_paper_exit_rules(void) {
    position_t p = {.entry=10000, .size=1, .stop=9900, .target=10100};
    assert(should_exit_paper(&p, 9890) == 1);
    assert(should_exit_paper(&p, 10110) == 1);
    assert(should_exit_paper(&p, 10050) == 0);
}

int main(void) {
    test_paper_exit_rules();
    return 0;
}

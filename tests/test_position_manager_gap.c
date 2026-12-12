#include <assert.h>
#include "../src/position_manager.h"

static void test_overnight_gap_filter_basic(void) {
    Position p = {.entry=10000, .overnight_gap=50};
    assert(overnight_gap_filter(&p, 120) == 0);
    assert(overnight_gap_filter(&p, 30) == 1);
}

int main(void) {
    test_overnight_gap_filter_basic();
    return 0;
}

#include <assert.h>
#include "../src/paper_position_manager.h"

static void test_vol_scale(void) {
    double vol = 0.02;
    double pos = paper_position_scale(vol);
    assert(pos > 0.0 && pos < 1.0);
}

int main(void) {
    test_vol_scale();
    return 0;
}

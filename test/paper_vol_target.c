#include <assert.h>

static double vol_target(double pos, double vol, double target) {
    if (vol <= 0.0) return pos;
    return pos * (target / vol);
}

int main(void) {
    assert(vol_target(100.0, 0.2, 0.1) == 50.0);
    assert(vol_target(100.0, 0.05, 0.1) == 200.0);
    assert(vol_target(0.0, 0.2, 0.1) == 0.0);
    return 0;
}

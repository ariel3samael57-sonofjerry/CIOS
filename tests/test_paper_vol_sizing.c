#include <assert.h>
static double vol_target(double vol, double target) { return target / vol; }
int main(void) {
    assert(vol_target(0.2, 0.1) == 0.5);
    assert(vol_target(0.5, 0.1) == 0.2);
    return 0;
}

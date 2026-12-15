#include <assert.h>

static double pos_size(double vol, double target) {
    if (vol <= 0.0) return 0.0;
    return target / vol;
}

int main(void) {
    assert(pos_size(0.2, 0.1) == 0.5);
    assert(pos_size(0.5, 0.1) == 0.2);
    assert(pos_size(0.0, 0.1) == 0.0);
    return 0;
}

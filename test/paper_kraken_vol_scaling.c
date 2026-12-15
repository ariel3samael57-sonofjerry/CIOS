#include <assert.h>
static double scale_pos(double vol, double target) {
    if (vol <= 0.0) return 0.0;
    return target / vol;
}
int main(void) {
    assert(scale_pos(0.2, 1.0) == 5.0);
    assert(scale_pos(0.5, 1.0) == 2.0);
    assert(scale_pos(0.0, 1.0) == 0.0);
    return 0;
}

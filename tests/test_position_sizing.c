#include <assert.h>
#include <math.h>

static double vol_scale(double vol, double target) {
    return (vol > 0.0) ? target / vol : 0.0;
}

int main(void) {
    assert(fabs(vol_scale(0.2, 0.1) - 0.5) < 1e-9);
    assert(fabs(vol_scale(0.05, 0.1) - 2.0) < 1e-9);
    assert(vol_scale(0.0, 0.1) == 0.0);
    return 0;
}

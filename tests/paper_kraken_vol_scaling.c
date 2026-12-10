#include <stddef.h>

static int test_vol_scale(void) {
    /* paper-only: volatility scaling position size */
    double vol = 0.02;
    double target = 0.01;
    double pos = target / vol;
    return (pos > 0.4 && pos < 0.6) ? 0 : 1;
}

int main(void) {
    return test_vol_scale();
}

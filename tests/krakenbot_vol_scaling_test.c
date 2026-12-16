#include <assert.h>

static int test_vol_scaling(void) {
    double hist_vol[3] = {0.25, 0.18, 0.30};
    double target_vol = 0.15;
    double sizes[3];
    for (int i = 0; i < 3; i++) {
        sizes[i] = target_vol / hist_vol[i];
        assert(sizes[i] > 0.0 && sizes[i] < 1.0);
    }
    return 0;
}

int main(void) {
    return test_vol_scaling();
}

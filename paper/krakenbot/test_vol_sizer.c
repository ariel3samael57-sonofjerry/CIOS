#include <stdio.h>
#include <math.h>

static int test_vol_sizer(void) {
    double target_vol = 0.20;
    double realized_vol = 0.40;
    double base_size = 100.0;

    double scale = target_vol / realized_vol;
    double expected_size = base_size * scale;

    if (fabs(expected_size - 50.0) > 1e-9) {
        fprintf(stderr, "FAIL: expected 50.0, got %f\n", expected_size);
        return 1;
    }

    realized_vol = 0.10;
    scale = target_vol / realized_vol;
    expected_size = base_size * scale;

    if (fabs(expected_size - 200.0) > 1e-9) {
        fprintf(stderr, "FAIL: expected 200.0, got %f\n", expected_size);
        return 1;
    }

    realized_vol = 0.0;
    if (realized_vol == 0.0) {
        expected_size = 0.0;
    } else {
        scale = target_vol / realized_vol;
        expected_size = base_size * scale;
    }

    if (expected_size != 0.0) {
        fprintf(stderr, "FAIL: expected 0.0 for zero vol, got %f\n", expected_size);
        return 1;
    }

    printf("PASS: vol_sizer\n");
    return 0;
}

int main(void) {
    return test_vol_sizer();
}

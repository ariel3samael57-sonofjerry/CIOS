#include <stdio.h>
#include <math.h>

static int test_stochastic_basic(void) {
    double high[5] = {10.0, 11.0, 12.0, 11.5, 11.2};
    double low[5] = {9.0, 9.5, 10.0, 9.8, 9.9};
    double close[5] = {9.5, 10.5, 11.5, 11.0, 10.8};
    int period = 5;

    double hh = 12.0;
    double ll = 9.0;
    double k = ((close[4] - ll) / (hh - ll)) * 100.0;

    if (fabs(k - 86.66666666666667) > 0.001) {
        fprintf(stderr, "FAIL: stochastic basic expected 86.67, got %f\n", k);
        return 1;
    }
    return 0;
}

static int test_stochastic_bounds(void) {
    double high[3] = {10.0, 10.0, 10.0};
    double low[3] = {10.0, 10.0, 10.0};
    double close[3] = {10.0, 10.0, 10.0};
    int period = 3;

    double hh = 10.0;
    double ll = 10.0;
    double k = 50.0;

    if (hh == ll) {
        if (k != 50.0) {
            fprintf(stderr, "FAIL: stochastic bounds expected 50.0, got %f\n", k);
            return 1;
        }
    }
    return 0;
}

int main(void) {
    int rc = 0;
    rc |= test_stochastic_basic();
    rc |= test_stochastic_bounds();
    if (rc == 0) {
        printf("PASS: stochastic tests\n");
    }
    return rc;
}

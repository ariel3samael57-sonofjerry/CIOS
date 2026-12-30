#include <stdio.h>
#include <math.h>

typedef struct {
    double price;
    double slippage_bps;
    double fill_price;
} Trade;

double compute_fill_price(double price, double slippage_bps) {
    return price * (1.0 + slippage_bps / 10000.0);
}

int run_robustness_test(double base_price, double max_slippage_bps, int steps) {
    double min_fill = base_price;
    double max_fill = base_price;

    for (int i = 0; i <= steps; i++) {
        double slippage = (max_slippage_bps * i) / steps;
        double fill = compute_fill_price(base_price, slippage);

        if (fill < min_fill) min_fill = fill;
        if (fill > max_fill) max_fill = fill;
    }

    double expected_min = base_price;
    double expected_max = base_price * (1.0 + max_slippage_bps / 10000.0);

    if (fabs(min_fill - expected_min) > 1e-9) return 1;
    if (fabs(max_fill - expected_max) > 1e-9) return 1;

    return 0;
}

int main(void) {
    int rc = run_robustness_test(100.0, 50.0, 10);
    if (rc != 0) {
        fprintf(stderr, "robustness test failed\n");
        return 1;
    }
    printf("robustness test passed\n");
    return 0;
}

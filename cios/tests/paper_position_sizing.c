#include <stdio.h>
#include <math.h>

static int check_drawdown(double current_equity, double peak_equity, double max_dd_pct) {
    if (peak_equity <= 0.0) return 0;
    double dd = (peak_equity - current_equity) / peak_equity;
    return dd > max_dd_pct;
}

int main(void) {
    int failures = 0;

    // Test 1: No drawdown
    if (check_drawdown(100.0, 100.0, 0.10)) {
        printf("FAIL: No drawdown detected\n");
        failures++;
    }

    // Test 2: Small drawdown within limit
    if (check_drawdown(95.0, 100.0, 0.10)) {
        printf("FAIL: Small drawdown within limit\n");
        failures++;
    }

    // Test 3: Drawdown at limit
    if (!check_drawdown(90.0, 100.0, 0.10)) {
        printf("FAIL: Drawdown at limit\n");
        failures++;
    }

    // Test 4: Drawdown exceeding limit
    if (!check_drawdown(85.0, 100.0, 0.10)) {
        printf("FAIL: Drawdown exceeding limit\n");
        failures++;
    }

    // Test 5: Zero peak equity
    if (check_drawdown(100.0, 0.0, 0.10)) {
        printf("FAIL: Zero peak equity\n");
        failures++;
    }

    if (failures == 0) {
        printf("PASS: All paper position sizing tests passed\n");
        return 0;
    }
    return 1;
}

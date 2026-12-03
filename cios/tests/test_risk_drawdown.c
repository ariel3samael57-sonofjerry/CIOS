#include <stdio.h>
#include <math.h>

static int test_drawdown_constraint(void) {
    double peak = 1000.0;
    double current = 950.0;
    double max_dd = 0.05;
    double dd = (peak - current) / peak;
    
    if (dd > max_dd) {
        return 1;
    }
    return 0;
}

static int test_position_sizing_with_dd(void) {
    double equity = 1000.0;
    double risk_per_trade = 0.01;
    double stop_distance = 0.02;
    double max_dd = 0.05;
    double current_dd = 0.04;
    
    double available_risk = equity * (max_dd - current_dd);
    if (available_risk <= 0) return 1;
    
    double position_size = available_risk / stop_distance;
    if (position_size > equity * risk_per_trade) {
        position_size = equity * risk_per_trade;
    }
    
    return position_size > 0 ? 0 : 1;
}

int main(void) {
    int failures = 0;
    if (test_drawdown_constraint() != 0) {
        printf("FAIL: drawdown constraint\n");
        failures++;
    }
    if (test_position_sizing_with_dd() != 0) {
        printf("FAIL: position sizing with dd\n");
        failures++;
    }
    if (failures == 0) printf("PASS\n");
    return failures;
}

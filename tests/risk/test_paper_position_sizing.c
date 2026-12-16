#include "../risk.h"
#include <assert.h>

static int test_fixed_fractional_risk(void) {
    double equity = 10000.0;
    double risk_pct = 0.02;
    double stop_dist = 50.0;
    double price = 100.0;
    double size = paper_position_size(equity, risk_pct, stop_dist, price);
    assert(size > 0.0 && size <= equity / price);
    return 0;
}

int main(void) {
    assert(test_fixed_fractional_risk() == 0);
    return 0;
}
